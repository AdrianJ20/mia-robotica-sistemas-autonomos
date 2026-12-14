# Trabajo final — desarrollo

Mismo robot del parcial: el brazo de 3 GDL de Ramzy, Hammad y Maged (2024), con los parámetros de la Tabla 2. Esta carpeta lleva el trabajo final por fases. La fase 1 deja el modelo dinámico integrado, simulado y validado, en MATLAB y en Python.

## Fase 1: modelo dinámico

\[
\tau = D(q)\,\ddot q + C(q,\dot q)\,\dot q + G(q) + k\,q + c\,\dot q
\]

Es el modelo de Lagrange de `trabajo-clase/modelo-3gdl/modelar_3gdl.m`, simplificado a forma cerrada para poder simular rápido y generar datos para la IA sin Symbolic Math Toolbox:

\[
\begin{aligned}
D_{11} &= I_{1yy} + m_1 Z_1^2 + I_{2xx} s_2^2 + I_{2yy} c_2^2 + m_2 X_2^2 c_2^2 + I_{3xx} s_{23}^2 + I_{3yy} c_{23}^2 + m_3 (l_2 c_2 + X_3 c_{23})^2 \\
D_{22} &= I_{2zz} + m_2 X_2^2 + I_{3zz} + m_3 (l_2^2 + X_3^2 + 2 l_2 X_3 c_3) \\
D_{23} &= I_{3zz} + m_3 (X_3^2 + l_2 X_3 c_3), \qquad D_{33} = I_{3zz} + m_3 X_3^2, \qquad D_{12} = D_{13} = 0 \\
G &= g\,\big[\,0,\; m_2 X_2 c_2 + m_3 (l_2 c_2 + X_3 c_{23}),\; m_3 X_3 c_{23}\,\big]^T
\end{aligned}
\]

\(C\) sale de los símbolos de Christoffel con las derivadas de \(D\). \(D\) no depende de \(q_1\), y \(G_1 = 0\) porque la primera articulación es vertical.

### MATLAB

La guía paso a paso, con la salida esperada número por número y qué hacer si algo no coincide, está en [`MANUAL-MATLAB.md`](MANUAL-MATLAB.md). En corto: en MATLAB Online, sube los `.m` de `matlab/` a una carpeta propia y, desde esa carpeta, ejecuta:

```matlab
simular_fase1
```

No hace falta ningún toolbox. El script imprime las comprobaciones y guarda cinco figuras en `matlab/figuras/`.

| Archivo | Qué hace |
| --- | --- |
| `parametros_final.m` | Tabla 2, supuestos y límites |
| `modelo_dinamico.m` | \(D\), \(C\), \(G\) y \(\partial D/\partial q\) |
| `par_motor.m` | Dinámica inversa |
| `aceleracion.m` | Dinámica directa, para `ode45` |
| `energia_total.m` | Cinética + gravitatoria + resortes |
| `quintica.m`, `punta_robot.m` | Referencia articular y punta, ecuaciones (6)–(8) |
| `modelo_paper.m` | \(M\) del Apéndice A y \(G\) de la ecuación (22), tal como las imprime el paper |
| `simular_fase1.m` | Las seis comprobaciones y las figuras |

Lo que tiene que imprimir, si el modelo está bien:

1. \(D\), \(G\) y el par en reposo en \(q = (0{,}4;\ 0{,}7;\ -0{,}8)\) rad iguales al simbólico: \(D_{11} = 0{,}0248\), \(D_{22} = 0{,}0298\), \(D_{23} = 0{,}0068\), \(D_{33} = 0{,}0030\); \(G = (0;\ 0{,}754;\ 0{,}180)\) N·m; par en reposo \((0{,}664;\ 1{,}916;\ -1{,}148)\) N·m. Las diferencias son del orden de \(10^{-5}\), porque el simbólico imprime cuatro decimales.
2. \(\dot D - 2C\) antisimétrica: del orden de \(10^{-16}\).
3. Sin amortiguamiento ni par, la energía constante: deriva relativa muy por debajo de \(10^{-6}\).
4. Con el amortiguador de la Tabla 2, la energía baja y nunca sube.
5. Movimiento del ensayo del paper (\(q_1\) de 0° a −43°, \(q_2\) de 90° a 16°, \(q_3\) de 0° a −45°), con una quíntica de 2 s: par inicial \((0;\ 2{,}608;\ 0)\), par final \((-1{,}246;\ 1{,}344;\ -1{,}146)\), \(\max|\tau| = (1{,}707;\ 2{,}608;\ 1{,}600)\) N·m. El par inverso, metido en `ode45`, devuelve la referencia con un error muy pequeño.
6. Contraste con el paper: la \(M\) impresa coincide con la forma cerrada usando el centro de masa en \(l + X\), y la \(G\) impresa coincide usando el centro de masa en \(l\). Las dos diferencias quedan en el redondeo de la máquina, por debajo de \(10^{-15}\). Los números de la comparación están en la sección siguiente.

### Contraste con el modelo del paper

El docente pide que el resultado coincida con lo que reporta el paper. El paper usa **dos centros de masa distintos para el mismo eslabón**:

| Dónde | CoM del eslabón 2 | CoM del eslabón 3 |
| --- | --- | --- |
| \(M\), Apéndice A (A1), (A5), (A6), (A9) | \(l_2 + X_2 = 0{,}447\) m | \(l_3 + X_3 = 0{,}365\) m |
| \(G\), ecuación (22), y potencial (15) | \(l_2 = 0{,}29\) m (punta) | \(l_3 = 0{,}24\) m (punta) |
| Este modelo | \(X_2 = 0{,}157\) m | \(X_3 = 0{,}125\) m |

Con los \(X\) de la Tabla 2, el centro de masa de \(M\) cae fuera de los eslabones, que miden 0,29 y 0,24 m. El de \(G\) cae en la punta, donde no hay masa concentrada: el paper da centros de masa y tensores, no cargas puntuales. Un mismo cuerpo no puede tener dos centros de masa. Por eso este modelo usa \(X\) medido desde la articulación anterior, el único que cae sobre el eslabón y que es el mismo en \(D\) y en \(G\).

Las pruebas `TestContraElPaper` y la sección 6 de `simular_fase1` demuestran que el álgebra del paper es exactamente la de este modelo, con su centro de masa en lugar del nuestro. La diferencia no está en el método: está en dónde se pone la masa.

Lo que cambia, en \(q = (0{,}4;\ 0{,}7;\ -0{,}8)\) rad:

| | Este modelo | Modelo impreso |
| --- | --- | --- |
| diag \(D\), kg·m² | \((0{,}0248;\ 0{,}0298;\ 0{,}0030)\) | \((0{,}0796;\ 0{,}0991;\ 0{,}0204)\) |
| \(G\), N·m | \((0;\ 0{,}754;\ 0{,}180)\) | \((0;\ 1{,}134;\ 0{,}346)\) |

En el movimiento del ensayo, \(\max|\tau_{\text{propio}} - \tau_{\text{paper}}| = (0{,}077;\ 0{,}581;\ 0{,}220)\) N·m.

Erratas del Apéndice A que se leen así:

- (A1) empieza con \(I_{2yy}\), que ya aparece multiplicado por \(C_2^2\). Se lee \(I_{1yy}\), el momento del eslabón 1 respecto del eje vertical. Su término \(m_1 Z_3^2\) se lee \(m_1 Z_1^2\).
- (A8): \(M_{32}\) no es dimensionalmente correcta (masa por largo, no por largo al cuadrado). Se usa \(M_{32} = M_{23}\), porque \(M\) es simétrica.
- (A4): \(M_{21}\) imprime \(2Y_2C_2\) donde \(M_{12}\) dice \(2Y_2Z_2C_2\). Con \(Y_2 = Z_2 = 0\) no cambia nada.

Con el ensayo dinámico no se puede comparar número a número: el paper reporta errores contra su banco (0,63°, 1,06° y 1,27° de error angular medio), pero no publica las curvas medidas.

### Python

```powershell
python -m unittest discover -s trabajo-final/python -v
```

Solo necesita numpy (`python/requirements.txt`). `python/dinamica.py` es la misma forma cerrada, y la usarán las fases de control e IA para generar datos. Las 18 pruebas comparan contra oráculos independientes de esa forma cerrada:

- los números del simbólico de `modelar_3gdl.m`;
- una cadena Denavit–Hartenberg con jacobianos por diferencias centrales;
- la punta que imprime el parcial en `trabajo-parcial-desarrollo/matlab/salida.md`;
- las propiedades físicas: \(D\) simétrica y definida positiva, \(\dot D - 2C\) antisimétrica, energía conservada sin amortiguamiento y decreciente con él;
- el par inverso del movimiento del paper, integrado con Runge–Kutta 4, que vuelve a la referencia;
- la \(M\) y la \(G\) transcritas del paper, que coinciden con la forma cerrada cuando se usa el centro de masa del paper.

## Supuestos

- \(k\) en N·m/rad y \(c\) en N·m·s/rad. El paper no imprime las unidades. La rigidez la midieron ellos; el amortiguamiento lo suponen.
- \(g = 9{,}81\) m/s². La Tabla 2 no trae la gravedad.
- \(l_2 = 0{,}29\) m, el valor publicado. El parcial mostró que la columna teórica de la Tabla 3 sale con unos 0,295 m.
- Centro de masa del eslabón 1: \(Y_1\) es la altura y \(Z_1\) el desplazamiento al costado. El paper no nombra esos ejes.
- El reposo de los resortes es \(q = 0\), como en la ecuación (15).
- Duración del movimiento del paper: 2 s. El paper no la da.
- Modelo rígido con un resorte y un amortiguador concentrados por articulación. No es el modelo flexible completo del paper.

## Fases siguientes

2. Control dinámico (PD + gravedad y par calculado) sobre una tarea de pick and place, e IA (MLP para la inversa y para identificar la dinámica).
3. Evaluación de robustez, informe final, presentación y demo.
