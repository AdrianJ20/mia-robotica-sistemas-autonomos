# Salida de `simular_fase1` en MATLAB Online

Corrida del 2026-12-14, con el procedimiento de `MANUAL-MATLAB.md`. Coincide con la salida esperada del manual en las seis secciones. Las figuras de esta corrida están en `figuras/`.

```text
1. Forma cerrada contra el simbolico, q = (0.4, 0.7, -0.8) rad
    0.0248         0         0
         0    0.0298    0.0068
         0    0.0068    0.0030

   max |D - D simbolico|     = 4.4e-05 kg m^2 (el simbolico imprime 4 decimales)
   G = [ 0.0000  0.7542  0.1800] N m, max |dif| = 2.5e-04
   par en reposo = [ 0.6640  1.9162 -1.1480] N m, max |dif| = 2.5e-04

2. max |N + N'| con N = Dpunto - 2C, 20 estados = 1.7e-18

3. Conservacion: E inicial = 2.740616 J, deriva relativa maxima = 4.21e-10

4. Amortiguado: E de 2.7406 J a 0.1987 J, max aumento entre pasos = -2.3e-09 J

5. Movimiento del paper, 2 s
   par inicial = [ 0.000  2.608  0.000] N m
   par final   = [-1.246  1.344 -1.146] N m
   max |tau|   = [ 1.707  2.608  1.600] N m
   par inverso y vuelta por ode45: max |q - q ref| = 9.5e-15 rad

6. Contraste con el paper en q = (0.4, 0.7, -0.8) rad
   CoM en M del paper: 0.447 y 0.365 m (eslabones de 0.29 y 0.24 m)
   max |M paper - forma cerrada con CoM en l + X| = 1.4e-17
   max |G paper - forma cerrada con CoM en l|     = 2.2e-16
   diag D: nuestra = [0.0248 0.0298 0.0030], paper = [0.0796 0.0991 0.0204] kg m^2
   G:      nuestra = [0.000 0.754 0.180], paper = [0.000 1.134 0.346] N m
   movimiento del paper: max |tau nuestro - tau paper| = [0.077 0.581 0.220] N m

Figuras guardadas en figuras/
```
