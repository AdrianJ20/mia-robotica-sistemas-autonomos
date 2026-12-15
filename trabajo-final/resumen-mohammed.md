# Resumen — Mohammed y Abdissa, 2026

**Tofik Kemal Mohammed y Chala Merga Abdissa.** *Robust model reference adaptive controller for 3-DOF planar manipulator.* Scientific Reports (2026) 16:4889. DOI: [10.1038/s41598-026-35309-8](https://doi.org/10.1038/s41598-026-35309-8).

Copia local: `pdf/mohammed-2026-3dof-planar.pdf`. Los dibujos de esta nota están en `resumen-mohammed.html`.

El paper estudia un brazo plano de tres rotaciones. La dinámica está acoplada, y un controlador adaptativo clásico se inestabiliza en cuanto aparece una perturbación. La propuesta es desacoplar el modelo, tratar el acoplamiento como incertidumbre, y controlar cada articulación con un MRAC robusto. Todo el resultado es simulación.

## Qué problema atacan

Un manipulador de tres eslabones pide un torque en cada articulación. Esos torques no actúan por separado: la inercia de un eslabón depende de los ángulos de los otros, y la gravedad empuja a los tres a la vez. El modelo completo se escribe, por Lagrange,

\[
M(\theta)\ddot\theta + C(\theta,\dot\theta)\dot\theta + G(\theta) = \tau.
\]

\(M\) es la matriz de inercia, \(C\dot\theta\) junta Coriolis y centrífuga, \(G\) es la gravedad y \(\tau\) son los tres torques.

Un MRAC convencional puede seguir una trayectoria si el modelo está bien y la incertidumbre entra por el mismo canal que el torque. Si la perturbación no entra por ese canal, las ganancias adaptativas siguen integrando el error, crecen sin cota y el lazo se inestabiliza. A eso le llaman deriva paramétrica. El paper quiere un controlador que siga la trayectoria y que no deje escapar las ganancias.

## El robot

Tres cuerpos rígidos, tres articulaciones de revolución, movimiento en el plano. No hay prismática. La posición del extremo sale de ir sumando cada eslabón con su ángulo absoluto:

\[
\begin{aligned}
x &= l_1\cos\theta_1 + l_2\cos(\theta_1+\theta_2) + l_3\cos(\theta_1+\theta_2+\theta_3), \\
y &= l_1\sin\theta_1 + l_2\sin(\theta_1+\theta_2) + l_3\sin(\theta_1+\theta_2+\theta_3), \\
z &= 0.
\end{aligned}
\]

\(\theta_1\) se mide desde el eje \(x\). \(\theta_2\) se mide desde el primer eslabón, así que el segundo queda a \(\theta_1+\theta_2\) de \(x\). Con el tercero pasa lo mismo: su ángulo absoluto es \(\theta_1+\theta_2+\theta_3\).

La Tabla 4 da los parámetros. Son iguales en los tres eslabones y son nominales, no medidos en un robot:

| Parámetro | Valor |
| --- | --- |
| Longitud \(l\) | 1 m |
| Masa \(m\) | 2 kg |
| Centro de masa \(l_c\) | 0,5 m |
| Inercia \(I\) | 2 kg·m² |
| Gravedad \(g\) | 9,81 m/s² |

El centro de masa está a la mitad del eslabón. La inercia es un escalar: en un robot plano solo entra el giro alrededor del eje perpendicular al plano.

La energía cinética de cada eslabón tiene dos partes, traslación del centro de masa y rotación. La potencial es \(m g y\), con \(y\) hacia arriba. El lagrangiano es \(L = K - P\), y las ecuaciones de Euler–Lagrange dan la forma \(M\ddot\theta + C\dot\theta + G = \tau\).

## Qué hacen con el acoplamiento

Despejan la aceleración:

\[
\ddot\theta = M^{-1}\tau - M^{-1}C\dot\theta - M^{-1}G.
\]

Cada \(\ddot\theta_i\) depende de los tres torques y de las tres velocidades. Ellos se quedan con el término propio, \(p_{ii} T_i\), y meten el resto en una incertidumbre: los torques cruzados, Coriolis, centrífuga y gravedad. Cada articulación pasa a ser un sistema de dos estados, ángulo y velocidad angular, con un solo torque.

Eso permite diseñar tres controladores iguales, uno por articulación. El precio es que la incertidumbre que apartaron no entra toda por el canal del torque. Parte queda como perturbación no emparejada, y esa es la que rompe al MRAC clásico.

## El controlador

MRAC significa control adaptativo por modelo de referencia. No se calcula un torque fijo. Se declara cómo debería comportarse la articulación, y las ganancias se corrigen en cada instante según el error.

El modelo de referencia es un sistema de segundo orden. Piden respuesta rápida y sin sobreimpulso: tiempo de asentamiento menor que 2 s y sobreimpulso nulo. De ahí salen \(\omega_n = 2\) y \(\zeta = 1\), y la matriz

\[
A_m = \begin{bmatrix} 0 & 1 \\ -4 & -4 \end{bmatrix}, \qquad \dot x_m = A_m x_m + B_m r.
\]

\(r\) es la trayectoria que se le pide al ángulo. \(x_m\) es cómo debería ir ese ángulo si el lazo fuera el modelo. \(x\) es el ángulo real y su velocidad. El error es \(e = x_m - x\).

La ley de control estima tres cosas en línea: una ganancia de estado \(k_x\), una ganancia de la referencia \(k_r\), y un término \(\Theta\) que intenta cancelar la incertidumbre. El torque de cada articulación es

\[
u = k_x x + k_r r - \Theta^{\mathsf T}\phi(x).
\]

La ley de adaptación sale de una función de Lyapunov. Sin perturbación, \(\dot V\) queda negativa y el error de seguimiento tiende a cero. Las ganancias no tienen que converger al valor ideal. Basta que se queden acotadas.

Con una perturbación acotada, aunque sea chica, esa cuenta ya no cierra: \(\dot V\) puede ser positiva cuando el error es pequeño, y nada impide que las ganancias deriven. El paper compara tres formas de frenarlas. Las cuatro, convencional incluida, usan la misma tasa de adaptación \(\Gamma = 1000\). El parámetro de modificación, cuando existe, es 0,003.

| Variante | Qué le agrega a la ley de adaptación |
| --- | --- |
| MRAC convencional | Nada. Integra el error tal cual. |
| Modificación \(\sigma\) | Resta un término proporcional a la propia ganancia. El freno no se apaga aunque el error ya sea chico. |
| Modificación \(e\) | El freno es proporcional a la ganancia y al tamaño del error. Si el error baja, el freno también. |
| Modificación óptima | El ajuste minimiza a la vez el error de seguimiento y el esfuerzo de adaptar. Es la que el paper defiende. |

## Qué simulan

No hay experimento en un robot real. Hay cuatro escenarios de simulación.

**Trayectoria rápida.** Le piden a cada ángulo

\[
\theta_m(t) = 0{,}6 - \cos(\pi t).
\]

En un periodo de 2 s el ángulo va de \(-0{,}4\) a \(1{,}6\) rad y vuelve. Primero corren el modelo sin la parte que habían llamado incertidumbre. Los cuatro controladores siguen. Después meten esa parte. El MRAC convencional deja crecer el error y las ganancias. \(\sigma\) y \(e\) estabilizan, con limitaciones. La modificación óptima es la que mejor sigue.

**Pick and place.** Otra trayectoria del extremo, pensada como tomar y dejar. Sin incertidumbre, todos andan. Con incertidumbre, \(\sigma\) se queda con error que no se va y con un par lleno de chattering. La óptima se pega a la referencia y el par sale suave.

**Perturbación externa.** Inyectan

\[
d(t) = 60\sin(20\pi t)
\]

en la dinámica que el torque no cancela directo. Es una senoide de 10 Hz y amplitud 60. El controlador solo ve posición y velocidad de las articulaciones. El MRAC robusto mantiene el error acotado. En el convencional, en 12 s las ganancias \(k_{x1}\), \(k_{x2}\) y \(k_r\) crecen sin límite. Eso no es un detalle numérico: un par que crece así satura el actuador.

**Masas y carga.** Suben cada masa 50 % respecto de la Tabla 4 y, en \(t = 6\,\mathrm{s}\), agregan una carga de 2 kg. El error del controlador robusto sigue acotado y los pares no se salen de límite. La modificación óptima es la que más cerca se queda de la referencia en el instante del cambio.

## Los números que publican

El índice de seguimiento es el ITAE: integra el valor absoluto del error multiplicado por el tiempo. Un ITAE más bajo es un seguimiento mejor. La otra tabla es la norma del esfuerzo de control, \(\lVert U\rVert_2\). Más baja quiere decir menos demanda al actuador.

ITAE, Tabla 6:

| Condición | Convencional | \(\sigma\) | \(e\) | Óptima |
| --- | ---: | ---: | ---: | ---: |
| Nominal | 2,358 | 10,506 | 2,266 | 2,291 |
| Perturbación | 16,677 | 31,398 | 19,084 | 10,724 |
| Incertidumbre | 23,15 | 43,5 | 22,65 | 21,77 |

Norma del esfuerzo, Tabla 7:

| Condición | Convencional | \(\sigma\) | \(e\) | Óptima |
| --- | ---: | ---: | ---: | ---: |
| Nominal | 9,95 | 9,887 | 9,934 | 9,923 |
| Perturbación | 69 | 64,31 | 64,79 | 64,35 |
| Incertidumbre | 17,76 | 12,01 | 12,8 | 11,76 |

En el caso nominal los cuatro se parecen, y el ITAE más bajo es el de la modificación \(e\), no el de la óptima. \(\sigma\) ahí es claramente peor. Donde la óptima se separa es con perturbación: 10,7 frente a 16,7 del convencional y 31,4 de \(\sigma\). Con incertidumbre de modelo también queda primera, y además pide el menor esfuerzo (11,76 frente a 17,76 del convencional).

El texto del paper le atribuye a la modificación óptima el mejor seguimiento en casi todos los escenarios. La Tabla 6 matiza el caso nominal. La ventaja que sí está en los números es la de perturbación e incertidumbre, que es el caso para el que armaron el controlador.

## Qué concluyen

El modelo en espacio de estados sale de quedarse con el término dominante de cada articulación y tratar el resto como incertidumbre. El MRAC convencional sigue la referencia cuando esa incertidumbre no estorba, y deriva cuando estorba. \(\sigma\), \(e\) y la modificación óptima devuelven estabilidad. Entre las tres, la óptima es la que mejor junta seguimiento y esfuerzo, porque el freno de la adaptación sale de un costo y no de un coeficiente fijo. Dejan para después el paso a hardware: sensores, saturación del actuador y un ensayo hardware-in-the-loop.

## Para este curso

El robot cumple el pedido de la clase 1: exactamente 3 grados de libertad, con longitudes, masas, centros de masa e inercias escritos en una tabla. La cinemática directa es la composición del plano. La dinámica de Lagrange ya está armada con esos datos.

Dos cuidados antes de copiar ecuaciones:

- La cinemática inversa impresa no cierra. En la expresión de \(\theta_3\) aparece \(y - \theta_1\sin\theta_1\): un ángulo restado de una longitud. Hay que rederivarla.
- La introducción mezcla robots paralelos y, en un párrafo, control de UAV. El modelo del brazo plano y la Tabla 4 son la parte que sirve.
