"""Fase 2, IA A: entrena el MLP 3-64-64-3 de la inversa y lo compara.

Correr desde la raiz del repositorio:
    python trabajo-final/python/fase2_ik_red.py
Escribe modelos/ik_red.npz, resultados/ik_red.json y figuras/f2_ik_*.png.
"""

import json
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import cinematica as cin
import dinamica as dn
import ik_red

AQUI = os.path.dirname(os.path.abspath(__file__))
SEMILLA = 0
EPOCAS = 400
Q_HOME = ik_red.Q_HOME

PUNTOS_S9 = {"sobreA": (0.32, 0.18, 0.22), "A": (0.32, 0.18, 0.06),
             "sobreB": (0.32, -0.18, 0.22), "B": (0.32, -0.18, 0.06)}


def _ruta(sub, nombre):
    os.makedirs(os.path.join(AQUI, sub), exist_ok=True)
    return os.path.join(AQUI, sub, nombre)


def _figura(fig, nombre):
    fig.tight_layout()
    fig.savefig(_ruta("figuras", nombre), dpi=150, facecolor="white")
    plt.close(fig)


def main():
    t0 = time.time()
    p = dn.parametros()
    print("Entrenando 3-64-64-3 con 20000/4000 muestras, %d epocas..." % EPOCAS)
    modelo, hist = ik_red.entrenar_ik(p, 20000, 4000, epocas=EPOCAS, semilla=SEMILLA)
    modelo.guardar(_ruta("modelos", "ik_red.npz"))
    Xp, Qp = ik_red.generar_dataset(4000, p, semilla=SEMILLA + 1000)
    met = ik_red.evaluar(modelo, p, Xp, Qp)

    print("\nMetricas sobre 4000 puntos de prueba")
    for k, v in met.items():
        print("  %-28s %s" % (k, ("%.4f" % v) if isinstance(v, float) else v))

    puntos = {}
    print("\nPuntos de la tarea S9 (error de punta, mm)")
    for nombre, xyz in PUNTOS_S9.items():
        x = np.array(xyz)
        qr = ik_red.inversa_red(x, modelo)
        qh, it = ik_red.inversa_hibrida(x, modelo, p)
        e_red = float(np.linalg.norm(dn.punta(qr, p) - x) * 1e3)
        e_hib = float(np.linalg.norm(dn.punta(qh, p) - x) * 1e3)
        puntos[nombre] = {"xyz": list(xyz), "error_red_mm": e_red, "error_hibrida_mm": e_hib,
                          "iteraciones_hibrida": int(it)}
        print("  %-7s red %.3f mm   red+DLS %.2e mm (%d iter)" % (nombre, e_red, e_hib, it))

    with open(_ruta("resultados", "ik_red.json"), "w") as f:
        json.dump({"semilla": SEMILLA, "epocas": EPOCAS, "metricas": met, "puntos_s9": puntos,
                   "perdida_val_final": hist["perdida_validacion"][-1]}, f, indent=2)

    # ---- figuras ----
    err = np.array([np.linalg.norm(dn.punta(ik_red.inversa_red(x, modelo), p) - x)
                    for x in Xp]) * 1e3
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.semilogy(hist["perdida_entrenamiento"], label="entrenamiento")
    ax.semilogy(hist["perdida_validacion"], label="validacion")
    ax.set(xlabel="Epoca", ylabel="MSE normalizado", title="Entrenamiento de la red de la inversa")
    ax.legend(); ax.grid(True, alpha=0.3)
    _figura(fig, "f2_ik_entrenamiento.png")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(err, bins=60, color="tab:blue")
    ax.axvline(met["error_punta_media_mm"], color="k", ls="--", label="media")
    ax.axvline(met["error_punta_p95_mm"], color="tab:red", ls="--", label="p95")
    ax.set(xlabel="Error de la punta (mm)", ylabel="Cantidad de puntos",
           title="Error de la punta de la red (prueba)")
    ax.legend(); ax.grid(True, alpha=0.3)
    _figura(fig, "f2_ik_histograma_error.png")

    rho, z = np.hypot(Xp[:, 0], Xp[:, 1]), Xp[:, 2]
    fig, ax = plt.subplots(figsize=(6, 4.5))
    sc = ax.scatter(rho, z, c=err, s=6, cmap="viridis", vmax=np.percentile(err, 99))
    fig.colorbar(sc, label="Error de la punta (mm)")
    ax.set(xlabel="rho (m)", ylabel="z (m)", title="Error de la red en el espacio de trabajo")
    ax.set_aspect("equal"); ax.grid(True, alpha=0.3)
    _figura(fig, "f2_ik_mapa_error.png")

    it_home = [cin.inversa_dls(x, Q_HOME, p)[1] for x in Xp[:1000]]
    it_hib = [ik_red.inversa_hibrida(x, modelo, p)[1] for x in Xp[:1000]]
    fig, ax = plt.subplots(figsize=(6, 4))
    mx = int(max(max(it_home), max(it_hib))) + 2
    bins = np.arange(0, mx + 1) - 0.5
    ax.hist(it_home, bins=bins, alpha=0.6, label="DLS desde q_home (media %.1f)" % np.mean(it_home))
    ax.hist(it_hib, bins=bins, alpha=0.6, label="DLS desde la red (media %.1f)" % np.mean(it_hib))
    ax.set(xlabel="Iteraciones de DLS", ylabel="Cantidad de puntos",
           title="Iteraciones de DLS segun la semilla")
    ax.legend(); ax.grid(True, alpha=0.3)
    _figura(fig, "f2_ik_iteraciones_dls.png")
    print("\nTiempo total: %.1f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
