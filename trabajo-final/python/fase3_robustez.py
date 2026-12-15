"""Fase 3: evaluacion de robustez de los cinco controladores (S17).

Correr desde la raiz del repositorio (usa varios procesos; tarda unos minutos):
    python trabajo-final/python/fase3_robustez.py
Necesita modelos/residuo.npz (fase2_identificacion.py). Escribe resultados/robustez.json y
figuras/f3_*.png.

1. Monte Carlo: 100 robots alrededor de la planta real (tolerancias en robustez.TOLERANCIAS),
   encoder de 12 bits, velocidad filtrada y un paso de retardo.
2. Sensibilidad al sensor: planta real, ruido del encoder de 0 a 0.05 grados.
3. Sensibilidad a wn: planta real, encoder de 12 bits.
4. La red sobre otro robot: planta nominal (no la identificada), sin ruido.
"""

import json
import os
import time
from concurrent.futures import ProcessPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import control as ct
import dinamica as dn
import identificacion as idn
import robustez as rb

AQUI = os.path.dirname(os.path.abspath(__file__))
N_MC = 100
SEMILLA = 0
WN = 40.0
SIGMAS_DEG = (0.0, 0.01, 0.025, 0.05)
WNS = (25.0, 40.0, 60.0)
CLAVES = ("error_suelta_mm", "max_punta_mm", "variacion_par", "frac_saturacion", "exito", "obstaculo")


def _ruta(sub, nombre):
    os.makedirs(os.path.join(AQUI, sub), exist_ok=True)
    return os.path.join(AQUI, sub, nombre)


def _figura(fig, nombre):
    fig.tight_layout()
    fig.savefig(_ruta("figuras", nombre), dpi=150, facecolor="white")
    plt.close(fig)


def caso(args):
    """Una corrida sobre una planta fija: 'real' (la identificada) o 'nominal'."""
    controlador, planta, sigma_deg, wn = args
    p = dn.parametros()
    tarea = ct.tarea_pick_and_place(p)
    base = idn.planta_real(p) if planta == "real" else p
    ruido = sigma_deg is not None
    rng = np.random.default_rng([SEMILLA, 99])
    if ruido:
        rb_sigma = np.deg2rad(sigma_deg)
        ley = rb._ley(controlador, tarea, p, ct.ganancias(p, tarea, wn=wn), rb._red())
        ley = rb.con_sensor(ley, 1e-3, rng, sigma_q=rb_sigma)
        res = ct.simular_lazo(ley, tarea, p, p_planta=idn.planta_en_tarea(base, tarea, 0.04))
        m = ct.metricas(res, tarea, p)
        m["variacion_par"] = rb.variacion_par(res["tau"])
        m["obstaculo"] = rb.dentro_obstaculo(res["q"][::10], tarea, p)
        m["exito"] = bool(m["error_suelta_mm"] < rb.TOL_SUELTA_MM and not m["obstaculo"]
                          and m["frac_saturacion"] <= rb.MAX_SATURACION)
    else:
        m = rb.evaluar_corrida(controlador, p, tarea, base, 0.04,
                               ct.ganancias(p, tarea, wn=wn), rb._red(), rng, ruido=False)
    return args, {k: m[k] for k in CLAVES}


def _resumen(filas, c):
    v = {k: np.array([f[c][k] for f in filas], dtype=float) for k in CLAVES}
    return {"exito_pct": 100 * float(np.mean(v["exito"])),
            "suelta_mediana_mm": float(np.median(v["error_suelta_mm"])),
            "suelta_p95_mm": float(np.percentile(v["error_suelta_mm"], 95)),
            "max_punta_mediana_mm": float(np.median(v["max_punta_mm"])),
            "max_punta_p95_mm": float(np.percentile(v["max_punta_mm"], 95)),
            "variacion_par_mediana_Nm": float(np.median(v["variacion_par"])),
            "saturacion_max_pct": 100 * float(np.max(v["frac_saturacion"])),
            "corridas_con_obstaculo": int(np.sum(v["obstaculo"]))}


def main():
    t0 = time.time()
    trabajos = max(1, min(20, (os.cpu_count() or 2) - 2))
    casos_s = [(c, "real", s, WN) for s in SIGMAS_DEG for c in rb.CONTROLADORES]
    casos_w = [(c, "real", 0.025, w) for w in WNS for c in rb.CONTROLADORES]
    casos_n = [(c, "nominal", None, WN) for c in ("ct", "ct_mlp", "ct_pid", "ct_pid_mlp")]
    with ProcessPoolExecutor(trabajos) as ex:
        filas = list(ex.map(rb.corrida_mc, [(i, SEMILLA, WN) for i in range(N_MC)]))
        extra = dict(ex.map(caso, casos_s + casos_w + casos_n))

    resumen = {c: _resumen(filas, c) for c in rb.CONTROLADORES}
    print("1. Monte Carlo: %d robots alrededor de la planta real, encoder de 12 bits" % N_MC)
    print("%-32s %7s %16s %16s %10s %7s" % ("", "Exito %", "Suelta med/p95", "Max med/p95", "Var. par", "Sat. %"))
    for c in rb.CONTROLADORES:
        r = resumen[c]
        print("%-32s %7.0f %7.2f / %6.2f %7.1f / %6.1f %10.4f %7.1f" % (
            rb.NOMBRES[c], r["exito_pct"], r["suelta_mediana_mm"], r["suelta_p95_mm"],
            r["max_punta_mediana_mm"], r["max_punta_p95_mm"], r["variacion_par_mediana_Nm"],
            r["saturacion_max_pct"]))

    print("\n2. Sensor (planta real, wn = 40): error al soltar (mm) / variacion del par (N m)")
    print("%-32s" % "" + "".join("%18s" % ("sigma %.3g deg" % s) for s in SIGMAS_DEG))
    for c in rb.CONTROLADORES:
        print("%-32s" % rb.NOMBRES[c] + "".join(
            "%9.2f / %6.3f" % (extra[(c, "real", s, WN)]["error_suelta_mm"],
                               extra[(c, "real", s, WN)]["variacion_par"]) for s in SIGMAS_DEG))

    print("\n3. wn (planta real, encoder de 12 bits): error al soltar (mm) / variacion del par (N m)")
    print("%-32s" % "" + "".join("%18s" % ("wn %.0f" % w) for w in WNS))
    for c in rb.CONTROLADORES:
        print("%-32s" % rb.NOMBRES[c] + "".join(
            "%9.2f / %6.3f" % (extra[(c, "real", 0.025, w)]["error_suelta_mm"],
                               extra[(c, "real", 0.025, w)]["variacion_par"]) for w in WNS))

    print("\n4. La red sobre otro robot (planta nominal, sin ruido): error al soltar / max (mm)")
    for args in casos_n:
        m = extra[args]
        print("%-32s %8.2f / %6.2f" % (rb.NOMBRES[args[0]], m["error_suelta_mm"], m["max_punta_mm"]))

    salida = {"n": N_MC, "semilla": SEMILLA, "wn": WN, "tolerancias": {
        k: list(v) if isinstance(v, tuple) else v for k, v in rb.TOLERANCIAS.items()},
        "sigma_q_deg": float(np.rad2deg(rb.SIGMA_Q)), "fc_velocidad_hz": rb.FC_VELOCIDAD,
        "exito": "error al soltar < %.0f mm, punta fuera del obstaculo, saturacion <= %.0f %%" % (
            rb.TOL_SUELTA_MM, 100 * rb.MAX_SATURACION),
        "montecarlo": resumen,
        "sensor": {rb.NOMBRES[c]: {str(s): extra[(c, "real", s, WN)] for s in SIGMAS_DEG}
                   for c in rb.CONTROLADORES},
        "wn": {rb.NOMBRES[c]: {str(w): extra[(c, "real", 0.025, w)] for w in WNS}
               for c in rb.CONTROLADORES},
        "red_en_planta_nominal": {rb.NOMBRES[a[0]]: extra[a] for a in casos_n}}
    with open(_ruta("resultados", "robustez.json"), "w") as f:
        json.dump(salida, f, indent=2)

    # ---- figuras ----
    nombres = [rb.NOMBRES[c].replace(" + ", "\n+ ") for c in rb.CONTROLADORES]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.5), gridspec_kw={"width_ratios": [2.2, 1]})
    datos = [[f[c]["error_suelta_mm"] for f in filas] for c in rb.CONTROLADORES]
    axs[0].boxplot(datos, tick_labels=nombres, whis=(5, 95), showfliers=True)
    axs[0].axhline(rb.TOL_SUELTA_MM, color="tab:red", ls="--", label="tolerancia 5 mm")
    axs[0].set_yscale("log")
    axs[0].set(ylabel="Error de la punta al soltar (mm)",
               title="Monte Carlo: %d robots (bigotes p5-p95)" % N_MC)
    axs[0].legend(loc="upper right"); axs[0].grid(True, axis="y", which="both", alpha=0.3)
    axs[0].tick_params(axis="x", labelsize=8)
    exito = [resumen[c]["exito_pct"] for c in rb.CONTROLADORES]
    axs[1].barh(range(len(exito))[::-1], exito, color="tab:green")
    axs[1].set_yticks(range(len(exito))[::-1], [rb.NOMBRES[c] for c in rb.CONTROLADORES], fontsize=8)
    for y, v in zip(range(len(exito))[::-1], exito):
        axs[1].text(v + 1, y, "%.0f %%" % v, va="center", fontsize=8)
    axs[1].set(xlim=(0, 115), xlabel="Exito (%)", title="Agarres exitosos")
    axs[1].grid(True, axis="x", alpha=0.3)
    _figura(fig, "f3_robustez_montecarlo.png")

    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for c in rb.CONTROLADORES:
        e = [max(extra[(c, "real", s, WN)]["error_suelta_mm"], 1e-3) for s in SIGMAS_DEG]
        v = [extra[(c, "real", s, WN)]["variacion_par"] for s in SIGMAS_DEG]
        axs[0].semilogy(SIGMAS_DEG, e, "o-", label=rb.NOMBRES[c])
        axs[1].plot(SIGMAS_DEG, v, "o-", label=rb.NOMBRES[c])
    axs[0].set(xlabel="Ruido del encoder (deg)", ylabel="Error al soltar (mm)",
               title="Precision frente al ruido")
    axs[1].set(xlabel="Ruido del encoder (deg)", ylabel="Variacion media del par por paso (N m)",
               title="Ruido que llega al motor")
    for ax in axs:
        ax.axvline(0.025, color="0.5", ls=":", lw=1)
        ax.grid(True, which="both", alpha=0.3)
    axs[1].legend(fontsize=8)
    _figura(fig, "f3_robustez_sensor.png")
    print("\nTiempo total: %.1f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
