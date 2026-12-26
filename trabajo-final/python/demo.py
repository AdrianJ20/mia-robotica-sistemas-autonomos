"""Demo animada del pick and place (fase 3, S18).

Correr desde la raiz del repositorio:
    python trabajo-final/python/demo.py
Necesita modelos/residuo.npz (fase2_identificacion.py). Escribe trabajo-final/demo/
pick_and_place.mp4 (ffmpeg) y pick_and_place.gif (Pillow).

Dos brazos lado a lado sobre la planta real con la carga y el encoder de 12 bits: PD + G
contra el par calculado PID con la red de la IA B. La pieza reposa en A, viaja con la pinza
entre el agarre y la suelta, y queda donde la pinza la solto: se ve si cae en B.
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import animation
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np

import control as ct
import dinamica as dn
import identificacion as idn
import robustez as rb

AQUI = os.path.dirname(os.path.abspath(__file__))
CARPETA = os.path.join(os.path.dirname(AQUI), "demo")
VISTA = (28, -25)  # elevacion y azimut de la camara, grados: A y B a cada lado de la caja


def posiciones(q, p):
    """Base, hombro, codo y punta (4 x 3), con la misma geometria que dinamica.punta."""
    c1, s1 = np.cos(q[0]), np.sin(q[0])
    r2, z2 = p["l2"] * np.cos(q[1]), p["l1"] + p["l2"] * np.sin(q[1])
    return np.array([[0.0, 0.0, 0.0], [0.0, 0.0, p["l1"]], [c1 * r2, s1 * r2, z2], dn.punta(q, p)])


def pieza(t, xyz_punta, tarea, xyz_soltadas):
    """Posicion de la pieza: en A antes del primer agarre, en la pinza mientras la lleva, y
    donde se solto por ultima vez. xyz_soltadas: un punto por cada viaje de la pieza."""
    lugar = np.asarray(tarea["xyz"]["A"], dtype=float)
    if ct.en_carga(t, tarea):
        return np.asarray(xyz_punta, dtype=float)
    for (_, suelta), xyz in zip(ct.intervalos_carga(tarea), np.reshape(xyz_soltadas, (-1, 3))):
        if t >= suelta:
            lugar = np.asarray(xyz, dtype=float)
    return lugar


def _caja(ax, ob):
    x0, x1 = ob["x"]
    y0, y1 = ob["y"]
    z0, z1 = 0.0, ob["z"][1]
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    caras = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    ax.add_collection3d(Poly3DCollection([v[c] for c in caras], facecolor="0.6", alpha=0.35,
                                         edgecolor="0.3", linewidth=0.5))


def animar(series, tarea, p, ruta, fps=25, dpi=100, vista=VISTA, tiempos=None):
    """Anima [(titulo, resultado de control.simular_lazo), ...] lado a lado y lo guarda.

    El formato sale de la extension: .gif con Pillow, .mp4 con ffmpeg. vista = (elevacion,
    azimut) en grados. tiempos: lista de instantes a dibujar (por defecto toda la tarea a fps)."""
    t = series[0][1]["t"]
    if tiempos is None:
        tiempos = np.arange(0.0, t[-1] + 1e-9, 1.0 / fps)
    marcos = np.searchsorted(t, np.asarray(tiempos, dtype=float))
    marcos = marcos[marcos < len(t)]
    datos = []
    for _, res in series:
        xyz = np.array([dn.punta(q, p) for q in res["q"]])
        xyz_ref = np.array([dn.punta(q, p) for q in res["q_ref"]])
        soltadas = []
        for (_, suelta), destino in zip(ct.intervalos_carga(tarea), tarea.get("destinos", ["B"])):
            soltada = xyz[min(int(np.searchsorted(t, suelta)), len(t) - 1)].copy()
            soltada[2] = tarea["xyz"][destino][2]  # cae sobre la mesa a la altura del destino
            soltadas.append(soltada)
        datos.append((res["q"], xyz, np.linalg.norm(xyz - xyz_ref, axis=1) * 1e3, soltadas))

    fig = plt.figure(figsize=(5.2 * len(series), 5.2))
    artistas = []
    for k, (titulo, _) in enumerate(series):
        ax = fig.add_subplot(1, len(series), k + 1, projection="3d")
        _caja(ax, tarea["obstaculo"])
        for nombre in ["A"] + tarea.get("destinos", ["B"]):
            a = tarea["xyz"][nombre]
            ax.scatter(*a, marker="x", color="k", s=40)
            ax.text(a[0], a[1], a[2] - 0.04, nombre)
        ref = np.array([dn.punta(q, p) for q in series[k][1]["q_ref"][::20]])
        ax.plot(ref[:, 0], ref[:, 1], ref[:, 2], "k--", lw=0.8, alpha=0.5)
        brazo, = ax.plot([], [], [], "-o", lw=4, color="tab:blue", markersize=5)
        traza, = ax.plot([], [], [], "-", lw=1.2, color="tab:orange")
        caja_pieza, = ax.plot([], [], [], "s", color="tab:red", markersize=8)
        texto = ax.text2D(0.02, 0.95, "", transform=ax.transAxes, fontsize=9)
        ax.set(xlim=(-0.05, 0.5), ylim=(-0.4 if "C" in tarea["xyz"] else -0.3, 0.3), zlim=(0.0, 0.45),
               xlabel="x (m)", ylabel="y (m)", zlabel="z (m)", title=titulo)
        ax.view_init(elev=vista[0], azim=vista[1])
        artistas.append((brazo, traza, caja_pieza, texto))

    def dibujar(n):
        i = marcos[n]
        for (q, xyz, err, soltadas), (brazo, traza, caja_pieza, texto) in zip(datos, artistas):
            pos = posiciones(q[i], p)
            brazo.set_data_3d(pos[:, 0], pos[:, 1], pos[:, 2])
            traza.set_data_3d(xyz[:i + 1:10, 0], xyz[:i + 1:10, 1], xyz[:i + 1:10, 2])
            pz = pieza(t[i], xyz[i], tarea, soltadas)
            caja_pieza.set_data_3d([pz[0]], [pz[1]], [pz[2]])
            texto.set_text("t = %.2f s   error de la punta = %.1f mm" % (t[i], err[i]))
        return [a for grupo in artistas for a in grupo]

    anim = animation.FuncAnimation(fig, dibujar, frames=len(marcos), blit=False)
    if ruta.endswith(".gif"):
        escritor = animation.PillowWriter(fps=fps)
    else:
        escritor = animation.FFMpegWriter(fps=fps, bitrate=1800)
    anim.save(ruta, writer=escritor, dpi=dpi)
    plt.close(fig)


def main():
    p = dn.parametros()
    tarea = ct.tarea_pick_and_place(p)
    g = ct.ganancias(p, tarea)
    planta = idn.planta_en_tarea(idn.planta_real(p), tarea)
    series = []
    for c in ("pd_g", "ct_pid_mlp"):
        ley = rb.con_sensor(rb._ley(c, tarea, p, g, rb._red()), 1e-3, np.random.default_rng(0))
        res = ct.simular_lazo(ley, tarea, p, p_planta=planta)
        m = ct.metricas(res, tarea, p)
        print("%-32s error al soltar %.2f mm, maximo %.1f mm" % (rb.NOMBRES[c], m["error_suelta_mm"],
                                                                 m["max_punta_mm"]))
        series.append((rb.NOMBRES[c], res))
    os.makedirs(CARPETA, exist_ok=True)
    animar(series, tarea, p, os.path.join(CARPETA, "pick_and_place.mp4"), fps=25)
    animar(series, tarea, p, os.path.join(CARPETA, "pick_and_place.gif"), fps=10, dpi=70)
    print("Demo guardada en %s" % CARPETA)


if __name__ == "__main__":
    main()
