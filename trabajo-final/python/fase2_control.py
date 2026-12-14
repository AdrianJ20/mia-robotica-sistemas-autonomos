"""Fase 2, control: PD + gravedad y par calculado sobre la tarea pick and place.

Correr desde la raiz del repositorio:
    python trabajo-final/python/fase2_control.py

Planta: modelo nominal + carga de 0.04 kg entre t_agarre y t_suelta. Los controladores usan
el modelo nominal sin carga. tau_max = 5 N m, lazo digital a 1 kHz. Escribe
resultados/control.json; esos numeros son la salida esperada de simular_fase2_control.m.
"""

import json
import os

import control as ct
import dinamica as dn

NOMBRES = ("PD + G", "Par calculado")
FILAS = (("RMSE error articular (deg)", "rmse_q_deg"), ("Max error articular (deg)", "max_q_deg"),
         ("RMSE error punta (mm)", "rmse_punta_mm"), ("Max error punta (mm)", "max_punta_mm"),
         ("Error punta al soltar (mm)", "error_suelta_mm"))


def tabla(m):
    """Texto de la tabla; el MATLAB imprime exactamente los mismos formatos."""
    out = ["%-34s %14s %14s" % ("Metrica", NOMBRES[0], NOMBRES[1])]
    for rotulo, k in FILAS:
        out.append("%-34s %14.4f %14.4f" % (rotulo, m[0][k], m[1][k]))
    for i in range(3):
        out.append("%-34s %14.4f %14.4f" % ("Max |tau%d| (N m)" % (i + 1), m[0]["max_tau"][i], m[1]["max_tau"][i]))
    out.append("%-34s %14.4f %14.4f" % ("Tiempo saturado (%)", 100 * m[0]["frac_saturacion"], 100 * m[1]["frac_saturacion"]))
    out.append("%-34s %14.4f %14.4f" % ("Energia (J)", m[0]["energia_J"], m[1]["energia_J"]))
    return "\n".join(out)


def main():
    p = dn.parametros()
    tarea = ct.tarea_pick_and_place(p)
    g = ct.ganancias(p, tarea)
    leyes = (lambda t, x: ct.ley_pd_g(t, x, tarea, p, g),
             lambda t, x: ct.ley_par_calculado(t, x, tarea, p, g))
    met = [ct.metricas(ct.simular_lazo(ley, tarea, p), tarea, p) for ley in leyes]
    print(tabla(met))
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")
    os.makedirs(carpeta, exist_ok=True)
    with open(os.path.join(carpeta, "control.json"), "w") as f:
        json.dump({"pd_g": met[0], "par_calculado": met[1]}, f, indent=2)


if __name__ == "__main__":
    main()
