"""Fase 2, IA B: identifica el residuo de dinamica inversa y lo usa en el par calculado.

Correr desde la raiz del repositorio:
    python trabajo-final/python/fase2_identificacion.py
Escribe modelos/residuo.npz, resultados/identificacion.json y figuras/f2_id_*.png.

Planta real S16 (k x 0.7, c x 1.4, friccion de Coulomb). Los controladores sólo conocen
el modelo nominal; la red 10-64-64-3 aprende dtau = tau_real - tau_nominal.
"""

import json
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import control as ct
import dinamica as dn
import identificacion as idn

AQUI = os.path.dirname(os.path.abspath(__file__))
SEMILLA = 0
CONTROLADORES = ("PD + G", "Par calculado", "Par calculado + MLP")
ESCENARIOS = (("Tarea S9, carga 0.04 kg", "s9", None),
              ("Tarea S9, carga 0.06 kg", "s9", 0.06),
              ("Tarea S9, carga 0.02 kg", "s9", 0.02),
              ("Movimiento del paper, sin carga", "paper", None))


def _ruta(sub, nombre):
    os.makedirs(os.path.join(AQUI, sub), exist_ok=True)
    return os.path.join(AQUI, sub, nombre)


def _figura(fig, nombre):
    fig.tight_layout()
    fig.savefig(_ruta("figuras", nombre), dpi=150, facecolor="white")
    plt.close(fig)


def _leyes(tarea, p, g, modelo):
    comp = idn.compensacion_red(modelo, tarea)
    return (lambda t, x: ct.ley_pd_g(t, x, tarea, p, g),
            lambda t, x: ct.ley_par_calculado(t, x, tarea, p, g),
            lambda t, x: ct.ley_par_calculado(t, x, tarea, p, g, compensacion=comp))


def main():
    t0 = time.time()
    p = dn.parametros()
    pr = idn.planta_real(p)

    modelo, hist = idn.entrenar_residuo(p, semilla=SEMILLA)
    modelo.guardar(_ruta("modelos", "residuo.npz"))
    Xt, Yt = idn.generar_dataset(10, p, SEMILLA + 5000, ruido=0.0)
    rmse = np.sqrt(np.mean((modelo.predecir(Xt) - Yt) ** 2, axis=0))
    print("Residuo en prueba (10 trayectorias nuevas, sin ruido)")
    print("  desviacion del residuo (N m): %s" % np.round(Yt.std(axis=0), 4))
    print("  RMSE de la red (N m):         %s" % np.round(rmse, 4))

    tareas = {"s9": ct.tarea_pick_and_place(p), "paper": idn.tarea_paper()}
    resultados, series = [], {}
    for rotulo, clave, masa in ESCENARIOS:
        tarea = tareas[clave]
        g = ct.ganancias(p, tarea)
        planta = idn.planta_en_tarea(pr, tarea, masa)
        fila = {"escenario": rotulo, "controladores": {}}
        print("\n%s" % rotulo)
        print("%-22s %10s %10s %10s %22s" % ("", "RMSE mm", "Max mm", "Suelta mm", "Max |tau| (N m)"))
        for nombre, ley in zip(CONTROLADORES, _leyes(tarea, p, g, modelo)):
            res = ct.simular_lazo(ley, tarea, p, p_planta=planta)
            m = ct.metricas(res, tarea, p)
            fila["controladores"][nombre] = m
            print("%-22s %10.2f %10.2f %10.2f %22s" % (nombre, m["rmse_punta_mm"], m["max_punta_mm"],
                                                     m["error_suelta_mm"], np.round(m["max_tau"], 2)))
            if masa is None and clave == "s9":
                series[nombre] = res
        resultados.append(fila)

    salida = {"semilla": SEMILLA, "red": [10, 64, 64, 3], "region_deg": np.rad2deg(idn.REGION).tolist(),
              "residuo_std_Nm": Yt.std(axis=0).tolist(), "residuo_rmse_Nm": rmse.tolist(),
              "escenarios": resultados}
    with open(_ruta("resultados", "identificacion.json"), "w") as f:
        json.dump(salida, f, indent=2)

    # ---- figuras ----
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.semilogy(hist["perdida_entrenamiento"], label="entrenamiento")
    ax.semilogy(hist["perdida_validacion"], label="validacion")
    ax.set(xlabel="Epoca", ylabel="MSE normalizado", title="Entrenamiento de la red del residuo")
    ax.legend(); ax.grid(True, alpha=0.3)
    _figura(fig, "f2_id_entrenamiento.png")

    n = int(idn.DURACION / idn.DT_MUESTREO)  # primera trayectoria de prueba (sin carga)
    tt = np.arange(n) * idn.DT_MUESTREO
    pred = modelo.predecir(Xt[:n])
    fig, axs = plt.subplots(3, 1, figsize=(7, 6), sharex=True)
    for i, ax in enumerate(axs):
        ax.plot(tt, Yt[:n, i], label="residuo real")
        ax.plot(tt, pred[:, i], "--", label="red")
        ax.set_ylabel("dtau%d (N m)" % (i + 1)); ax.grid(True, alpha=0.3)
    axs[0].legend(loc="upper right"); axs[0].set_title("Residuo de dinamica inversa en una trayectoria nueva")
    axs[-1].set_xlabel("t (s)")
    _figura(fig, "f2_id_residuo.png")

    tarea = tareas["s9"]
    fig, ax = plt.subplots(figsize=(7, 4))
    for nombre, res in series.items():
        xyz = np.array([dn.punta(q, p) for q in res["q"]])
        xyz_ref = np.array([dn.punta(q, p) for q in res["q_ref"]])
        ax.semilogy(res["t"], 1e3 * np.linalg.norm(xyz - xyz_ref, axis=1) + 1e-3, label=nombre)
    ax.axvspan(tarea["t_agarre"], tarea["t_suelta"], color="0.85", label="con carga")
    ax.set(xlabel="t (s)", ylabel="Error de la punta (mm)",
           title="Tarea S9 sobre la planta real")
    ax.legend(); ax.grid(True, which="both", alpha=0.3)
    _figura(fig, "f2_id_error_tarea.png")

    fig, ax = plt.subplots(figsize=(8, 4))
    x, ancho = np.arange(len(resultados)), 0.27
    for j, nombre in enumerate(CONTROLADORES):
        v = [f["controladores"][nombre]["max_punta_mm"] for f in resultados]
        ax.bar(x + (j - 1) * ancho, v, ancho, label=nombre)
    ax.set_xticks(x, [f["escenario"].replace(", ", "\n") for f in resultados])
    ax.set_yscale("log")
    ax.set(ylabel="Error maximo de la punta (mm)", title="Generalizacion sobre la planta real")
    ax.set_ylim(top=2e3)
    ax.legend(loc="upper center", ncol=3); ax.grid(True, axis="y", which="both", alpha=0.3)
    _figura(fig, "f2_id_generalizacion.png")
    print("\nTiempo total: %.1f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
