# Papers candidatos — robot de 3 grados de libertad

Pedido de la clase 1: un paper de un robot de **exactamente 3 grados de libertad**, con longitudes y, de ser posible, centros de masa y tensores de inercia. El trabajo final es simulación. La cinemática directa define el entorno; la inversa y el control los elige el grupo. Visión y lenguaje natural entran en la aplicación, no tienen que estar en el paper.

Los tres PDF están en `pdf/`.

## Cuál llevar a la siguiente clase

**Mohammed y Abdissa (2026).** Es un manipulador plano de tres rotaciones, y la Tabla 4 trae longitud, masa, centro de masa y momento de inercia de cada eslabón. Con eso se puede armar la dinámica de Lagrange sin inventar datos.

El momento es un escalar, no una matriz 3×3. En un robot plano solo interviene la inercia alrededor del eje perpendicular al plano, así que ese escalar es el término útil del tensor. Los números son nominales (1 m, 2 kg, 2 kg·m²), no medidos en un robot físico.

Si el profesor pide un tensor 3×3 escrito componente por componente, el que lo trae es Naveen, Shah y Misra (2018), con la salvedad de que el sistema completo es un robot espacial de 12 grados de libertad y aquí se usaría un solo brazo de tres eslabones. Si pide un robot industrial real, el candidato es Kostić y colaboradores (2001): tres rotaciones (cintura, hombro y codo), pero los parámetros dinámicos salen como un conjunto base identificado, no como masa, centro de masa y tensor por separado.

---

## 1. Mohammed y Abdissa, 2026 — el que conviene proponer

Tofik Kemal Mohammed y Chala Merga Abdissa. *Robust model reference adaptive controller for 3-DOF planar manipulator*. Scientific Reports, 2026. DOI: [10.1038/s41598-026-35309-8](https://doi.org/10.1038/s41598-026-35309-8). Acceso abierto. Copia en `pdf/mohammed-2026-3dof-planar.pdf`. Es el artículo publicado: Scientific Reports (2026) 16:4889, 29 páginas.

Robot: tres eslabones rígidos, tres articulaciones rotativas, movimiento en el plano. La cinemática directa es la composición de la clase:

\[
x = l_1\cos\theta_1 + l_2\cos(\theta_1+\theta_2) + l_3\cos(\theta_1+\theta_2+\theta_3)
\]

\[
y = l_1\sin\theta_1 + l_2\sin(\theta_1+\theta_2) + l_3\sin(\theta_1+\theta_2+\theta_3)
\]

Tabla 4 del paper, parámetros físicos:

| | Eslabón 1 | Eslabón 2 | Eslabón 3 |
| --- | --- | --- | --- |
| Longitud \(l\) | 1 m | 1 m | 1 m |
| Masa \(m\) | 2 kg | 2 kg | 2 kg |
| Centro de masa \(l_c\) | 0,5 m | 0,5 m | 0,5 m |
| Inercia \(I\) | 2 kg·m² | 2 kg·m² | 2 kg·m² |

\(g = 9{,}81\,\mathrm{m/s^2}\). El centro de masa está a la mitad del eslabón. El paper escribe la matriz de inercia \(M(\theta)\) y los términos de Coriolis con esas variables, por Lagrange. El control del paper es MRAC robusto; el curso permite otro método (geométrico, mínimos cuadrados amortiguados, redes, control moderno o lógica difusa) siempre que el resultado se compare con lo que reporta el paper: seguimiento de trayectoria.

Dos cuidados antes de defenderlo:

- La cinemática inversa impresa tiene expresiones que no cierran (en una de ellas aparece \(y - \theta_1\sin\theta_1\), mezclando un ángulo con una longitud). Conviene rederivarla. Es parte del trabajo, no un dato para copiar.
- La introducción mezcla robots paralelos y, en un párrafo, métodos de UAV. El artículo publicado sigue desprolijo en esos pasajes. El modelo del brazo plano y la Tabla 4 sí sirven.

---

## 2. Naveen, Shah y Misra, 2018 — el que trae el tensor completo

B. Naveen, Suril V. Shah y Arun K. Misra. *Momentum model-based minimal parameter identification of a space robot*. arXiv:1809.00367, 2018. PDF: [arxiv.org/pdf/1809.00367](https://arxiv.org/pdf/1809.00367), copia en `pdf/naveen-2018-space-robot.pdf`.

El sistema del paper es un robot espacial de dos brazos y base libre: 12 grados de libertad. Cada brazo tiene tres articulaciones rotativas. La Tabla 2 publica, para cada eslabón, masa, centro de masa en \(x,y,z\) y las seis componentes del tensor. Abajo, el brazo de los eslabones L1, L2 y L3, columna «T» (valores verdaderos de la simulación). L4–L6 es el otro brazo. L0 es la base.

| | L1 | L2 | L3 |
| --- | --- | --- | --- |
| Masa (kg) | 50 | 40 | 30 |
| Centro de masa \(x\) (m) | 0,6 | 0,4 | 0,7 |
| Centro de masa \(y\) (m) | 0,05 | −0,45 | 0,4 |
| Centro de masa \(z\) (m) | −0,07 | −0,05 | 0,3 |
| \(I_{xx}\) (kg·m²) | 3,1 | 1,15 | 24,45 |
| \(I_{yy}\) | 1,89 | 1,68 | 28,56 |
| \(I_{zz}\) | 20,51 | 18,67 | 35,53 |
| \(I_{xy}\) | 1,9 | 0,61 | 9,78 |
| \(I_{yz}\) | 3,65 | 1,75 | 9,1 |
| \(I_{zx}\) | 3,9 | 1,5 | 10,23 |

El tensor de cada eslabón, en su centro de masa, es

\[
I = \begin{bmatrix} I_{xx} & I_{xy} & I_{zx} \\ I_{xy} & I_{yy} & I_{yz} \\ I_{zx} & I_{yz} & I_{zz} \end{bmatrix}.
\]

Por qué no es la primera opción: el paper no es de un robot de 3 grados de libertad. Habría que fijar la base y quedarse con un brazo, y decirlo. En el espacio no hay gravedad; el curso va a usar energía potencial, así que \(g\) hay que incorporarla al pasar el modelo a un brazo fijo en tierra. Las longitudes de Denavit–Hartenberg no están en una tabla propia: entran dentro de los parámetros mínimos del apéndice.

---

## 3. Kostić, Hensen, de Jager y Steinbuch, 2001 — el robot industrial real

Dragan Kostić, R. H. A. Hensen, Bram de Jager y Maarten Steinbuch. *Modeling and identification of an RRR-robot*. 40th IEEE Conference on Decision and Control, Orlando, 2001, pp. 1144–1149. DOI: [10.1109/CDC.2001.981039](https://doi.org/10.1109/CDC.2001.981039). Copia de los autores en la TU/e: [pure.tue.nl](https://pure.tue.nl/ws/files/3356185/Metis252384.pdf), guardada en `pdf/kostic-2001-rrr.pdf`.

El seguimiento, con la cinemática y la dinámica en forma cerrada y una tarea de escritura, es: Kostić et al., *Closed-form kinematic and dynamic models of an industrial-like RRR robot*, IEEE ICRA 2002. DOI: [10.1109/ROBOT.2002.1014724](https://doi.org/10.1109/robot.2002.1014724).

Arquitectura: tres rotaciones, cintura, hombro y codo, la de un industrial antropomorfo. Actuación directa, sin reductores. Dinámica por Lagrange–Euler. La cinemática directa e inversa están en forma cerrada. Los parámetros inerciales se identifican por mínimos cuadrados a partir de trayectorias de excitación. Hay fricción (LuGre en este paper; una red neuronal en el de 2002).

Lo que no cumple del pedido: no publican una tabla con masa, centro de masa y tensor de cada eslabón. Publican el conjunto base, 15 o 16 combinaciones identificables. En la sección 4.3 dan, entre otros,

\[
p_1 = 0{,}3654,\; p_2 = -0{,}0235,\; p_3 = 0{,}2007,\; p_4 = 0.
\]

Esas \(p_i\) no son las masas ni los \(I_{xx}\). La Tabla 1 de parámetros de Denavit–Hartenberg está en el PDF como tabla gráfica; el texto no la recupera. Las longitudes hay que leerlas de esa tabla en el PDF, no de esta nota.

Sirve si el profesor acepta un robot real de 3 grados de libertad cuyo modelo dinámico ya está identificado, aunque no en la forma «un tensor por eslabón».

---

## Qué no conviene

- El PUMA 560 (Armstrong, Khatib y Burdick, 1986) tiene masas, centros de masa y tensores medidos, pero el robot es de 6 grados de libertad. El pedido dice tres.
- Un paralelo 3RRR también tiene 3 grados de libertad y a veces publica masas e inercias, pero el curso está armado sobre una cadena serial: matriz homogénea, algoritmo de Denavit–Hartenberg y cinemática inversa geométrica de un manipulador.
- Papers que ponen \(l = 1\), \(m = 1\) sin decir de dónde salen dejan el mismo hueco que el profesor quiere evitar. El de Mohammed y Abdissa usa números redondos, pero están declarados en una tabla y entran en las ecuaciones.

## Para la clase que viene

Llevar el de Mohammed y Abdissa y preguntar dos cosas: si el momento de inercia escalar del plano le alcanza, y si prefiere en cambio el brazo con tensor completo (Naveen) o el RRR industrial identificado (Kostić).
