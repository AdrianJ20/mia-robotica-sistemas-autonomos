# Salida de `simular_fase2_control` en MATLAB Online

Corrida del 2026-12-14, con la sección 8 de `MANUAL-MATLAB.md`. Coincide con `python/fase2_control.py` en los cuatro decimales de las diez filas. Las figuras `f2_*` de esta corrida están en `figuras/`. Ninguna punta entra al obstáculo: la altura mínima sobre la caja es 0,213 m con PD + G y 0,216 m con par calculado (techo de la caja: 0,15 m).

```text
Metrica                                    PD + G  Par calculado
RMSE error articular (deg)                 2.4546         0.3223
Max error articular (deg)                 10.0303         0.9850
RMSE error punta (mm)                     23.9851         2.5914
Max error punta (mm)                      64.4303         4.4061
Error punta al soltar (mm)                 7.2346         3.3231
Max |tau1| (N m)                           1.6497         1.8230
Max |tau2| (N m)                           3.3815         3.3924
Max |tau3| (N m)                           2.7480         2.9408
Tiempo saturado (%)                        0.0000         0.0000
Energia (J)                                5.6428         5.4847

Figuras guardadas en figuras/
```
