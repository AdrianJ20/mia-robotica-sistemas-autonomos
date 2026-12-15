# Video: modelar el manipulador de 3 GDL

Una persona graba y una persona sube. Duración: 10 a 15 minutos. El archivo que se explica es `modelar_3gdl.m`, en esta misma carpeta.

El robot es el de Ramzy, Hammad y Maged (2024), el mismo del parcial. El parcial hizo la cinemática. Este video hace el modelo dinámico por Lagrange, con las masas, los centros de masa y los momentos de la Tabla 2.

## Antes de grabar

1. Abre MATLAB Online.
2. Sube `modelar_3gdl.m`.
3. Corre el archivo una vez, completo. Hace falta Symbolic Math Toolbox, el mismo que ya usaron con el manipulador de 2 GDL. La primera pasada puede tardar un poco: está derivando la matriz de inercia.
4. La ventana de comandos tiene que cerrar con estos valores, en la postura `q = (0.4, 0.7, -0.8)` rad. Si el formato muestra más decimales, las primeras cifras son estas.

Error de la punta contra las ecuaciones (6)–(8): ceros, del orden de `1e-16` o exactamente 0.

`D`, en kg·m²:

```
0.0248    0        0
0         0.0298   0.0068
0         0.0068   0.0030
```

`G`, en N·m: `0`, `0.754`, `0.180`.

Par en reposo, en N·m: `0.664`, `1.916`, `-1.148`.

La línea `D simetrica` tiene que quedar en cero. Si `D` no sale simétrica, hay un error y no se graba todavía.

5. Agranda la letra del editor hasta que se lea en el video. En MATLAB Online es el zoom del navegador.

## Cómo grabar

Graba solo la ventana de MATLAB: el editor con el `.m` y la ventana de comandos. Deja fuera el chat, el correo y las carpetas de la clase.

En Mac: QuickTime, Archivo, Nueva grabación de pantalla. Antes de empezar, en el menú de la grabación elige el micrófono. Recorta el área a la ventana de MATLAB.

En Windows: Xbox Game Bar con Win+Alt+R, o la grabación de la herramienta Recortes, con el micrófono activado.

Córrelo una vez, completo, antes de hablar. El archivo ya imprime la punta, `D`, `G` y los dos pares. No escribas nada en la ventana de comandos: ni `tau`, ni `D`, ni `q`. Si esa ventana se borra, se vuelve a correr el archivo. No se reconstruye a mano.

Durante el video el cursor se queda en el editor, en la sección que dice cada tramo. Las secciones son los títulos que empiezan con `%%`. En MATLAB se ven en la barra de secciones, a la izquierda del editor. Recién al último tramo se hace clic en la ventana de comandos y se lee lo que ya está impreso.

Habla una sola persona. Con las ecuaciones leídas en voz alta son unos trece minutos. Si te acercas a 15, en Christoffel di la idea y no recites los tres subíndices.

La letra cursiva que está debajo de cada fórmula dice qué representa. No se leen los símbolos ni las cifras uno por uno.

## Qué decir

### 0:00 a 1:20. El robot

"Este video modela el manipulador de tres grados de libertad que el grupo ya eligió: el brazo de Ramzy, Hammad y Maged, 2024. Tiene tres articulaciones rotativas. La primera gira alrededor de un eje vertical y las dos siguientes alrededor de ejes horizontales paralelos. En el parcial se simuló la cinemática. Aquí se arma el modelo dinámico. El par que tiene que hacer el motor es este."

$$
\tau = D\ddot{q} + C\dot{q} + G + k\,q + c\,\dot{q}
$$

*Es el par de cada motor. La inercia responde a la aceleración, Coriolis a la velocidad, y se suman el peso, el resorte y el amortiguador.*

En pantalla: el comentario de las líneas 1 a 15. No bajes todavía a la línea 133, donde está escrita `tau`. Esa línea se muestra a los 7 minutos.

### 1:20 a 3:00. La Tabla 2

"Los números salen de la Tabla 2 del paper. l2 se queda en 0.29, que es el valor publicado. Los momentos principales están en estas tres matrices diagonales. El paper dice que los productos de inercia se toman como cero, que la dinámica del motor se desprecia y que el peso del motor ya va dentro de la masa del eslabón. La rigidez la midieron ellos. El amortiguamiento lo suponen. El PDF no escribe la unidad de k ni de c. g es el de los scripts de la clase: la Tabla 2 no trae la gravedad."

$$
\begin{aligned}
l_1 &= 0.04,\quad l_2 = 0.29,\quad l_3 = 0.240 \\
m_1 &= 0.77189,\quad m_2 = 0.215,\quad m_3 = 0.14752 \\
I_1 &= \operatorname{diag}(2.47\times 10^{-4},\; 1.83\times 10^{-3},\; 1.86\times 10^{-3}) \\
I_2 &= \operatorname{diag}(3.82\times 10^{-5},\; 1.60\times 10^{-3},\; 1.59\times 10^{-3}) \\
I_3 &= \operatorname{diag}(4.26\times 10^{-5},\; 7.45\times 10^{-4},\; 7.25\times 10^{-4}) \\
k_{1f} &= k_{2f} = k_{3f} = 1.66,\quad c_{1f} = c_{2f} = c_{3f} = 1.3,\quad g = 9.81
\end{aligned}
$$

*Son los datos del banco: largo, masa y tensor de cada eslabón, la rigidez de los resortes, el amortiguamiento y la gravedad. El tensor solo trae los momentos principales.*

En pantalla: sección `%% 1. Parametros de la Tabla 2`, líneas 20 a 48. El cursor puede quedarse en `l1` (línea 21) y bajar hasta `g` (línea 48).

### 3:00 a 5:00. Dónde está cada masa

"La cadena es la misma Denavit–Hartenberg del parcial. Cada fila es esta."

$$
{}^{i-1}T_i = R_z(\theta)\,T(a,0,d)\,R_x(\alpha)
$$

*Pasa del sistema de una articulación al de la siguiente: gira el ángulo, recorre el eslabón y deja el eje listo para la articulación que sigue.*

"La punta se compara con las ecuaciones (6), (7) y (8). En la ventana de comandos ese error sale en cero."

$$
\begin{aligned}
p_x &= \cos q_1\big(l_2\cos q_2 + l_3\cos(q_2+q_3)\big) \\
p_y &= \sin q_1\big(l_2\cos q_2 + l_3\cos(q_2+q_3)\big) \\
p_z &= l_1 + l_2\sin q_2 + l_3\sin(q_2+q_3)
\end{aligned}
$$

*Es la posición de la punta. El giro de la cintura reparte el alcance entre equis y ye. La altura suma la columna y lo que suben el brazo y el antebrazo.*

"El paper llama a X, Y, Z la distancia de la articulación al centro de masa. En el eslabón 2 esa distancia es 0.157 m y el eslabón mide 0.29 m. En el eslabón 3 es 0.125 m y el eslabón mide 0.24 m. Las dos masas quedan sobre el eslabón, medidas desde la articulación anterior. Por eso la traslación de la fila DH se corta en X2 y en X3, no en el largo completo.

El eslabón 1 trae el vector (0, 0.04, 0.0245). Y1 es igual a l1, así que esa coordenada se toma como la altura de la masa, y Z1 como un desplazamiento de 2.45 cm al costado. El paper no le pone nombre a esos tres ejes. El apéndice A escribe términos del tipo l2 más X2, pero esas líneas salen partidas en el PDF. Usar esa suma pondría el centro de masa del segundo eslabón en 0.447 m, fuera de los 0.29 m del eslabón. Por eso el script no la usa."

En pantalla: sección `%% 2. Cadena y centros de masa`, líneas 50 a 79. La fila Denavit–Hartenberg es `T01`, `T12` y `T23` (líneas 56 a 58). La punta del paper es `punta_paper` (líneas 77 a 79). Los centros de masa son `p1` (línea 65), `T2c` (línea 68) y `T3c` (línea 69).

### 5:00 a 7:00. D, C y G

"El jacobiano lineal es la derivada de la posición de cada centro de masa respecto de q. El angular lleva el eje de cada articulación que mueve a ese eslabón. El eje de q tres coincide con el de q dos, porque los dos giros son paralelos."

$$
J_{v_i} = \frac{\partial p_i}{\partial q}, \qquad
J_{\omega_1} = [z_0\ \ 0\ \ 0],\ 
J_{\omega_2} = [z_0\ \ z_1\ \ 0],\ 
J_{\omega_3} = [z_0\ \ z_1\ \ z_2]
$$

*El primero dice cómo se mueve el centro de masa cuando cambian los ángulos. El segundo dice alrededor de qué ejes gira cada eslabón. El antebrazo gira con los mismos ejes que el brazo.*

$$
D = \sum_{i=1}^{3} \Big( m_i J_{v_i}^{\top} J_{v_i} + J_{\omega_i}^{\top} R_i I_i R_i^{\top} J_{\omega_i} \Big)
$$

*Es la inercia del brazo. Junta, en cada eslabón, la masa que se traslada y el tensor que gira. Es la misma cuenta del script de dos grados de libertad de la clase.*

$$
K = \frac12 \dot{q}^{\top} D \dot{q} = \sum_{i=1}^{3} \Big( \frac12 m_i v_i^{\top} v_i + \frac12 \omega_i^{\top} I_i \omega_i \Big)
$$

*Es la energía de estar en movimiento: la del centro de masa que viaja y la del eslabón que gira. Con la matriz de inercia, las dos quedan en una sola cuenta.*

"Ce sale del lazo de Christoffel."

$$
C_{kj} = \sum_{i=1}^{3} \frac12 \left( \frac{\partial D_{kj}}{\partial q_i} + \frac{\partial D_{ki}}{\partial q_j} - \frac{\partial D_{ij}}{\partial q_k} \right) \dot{q}_i
$$

*Es el par que aparece por la velocidad, cuando la inercia cambia al moverse el brazo. Cada término sale de esa variación y va multiplicado por una velocidad.*

"La altura es zeta, porque el eje de la base apunta hacia arriba."

$$
E_p = -\sum_{i=1}^{3} m_i\, g_0^{\top} p_i, \qquad g_0 = \begin{bmatrix} 0 \\ 0 \\ -g \end{bmatrix}, \qquad G = \frac{\partial E_p}{\partial q}
$$

*La potencial guarda la altura de cada masa. El peso apunta hacia abajo. Ge es el par que ese peso hace en cada articulación.*

"La primera componente de ge sale cero. La primera articulación es vertical: girarla no cambia la altura de ninguna masa, y la gravedad no hace par sobre ella."

En pantalla, en este orden: sección `%% 3` líneas 81 a 94 (`Jv1` en la 83 y `Jw3` en la 94), sección `%% 4` líneas 96 a 101 (la suma de `D` está en las líneas 98 a 100), sección `%% 5` líneas 103 a 115 (el lazo `for fila`) y sección `%% 6` líneas 117 a 123 (`Ep` en la 122 y `G` en la 123). Si el tiempo aprieta, de Christoffel di solo la cursiva y no recorras el `for`.

### 7:00 a 9:30. El par, y la ecuación (19)

"La ecuación (19) del paper separa la gravedad y el resorte. Tau sub efe es el par de los resortes."

$$
M(q)\ddot{q} + C(q,\dot{q})\dot{q} + G(q) = \tau + \tau_f
$$

*Es la ecuación del paper. A la izquierda está el movimiento del brazo. A la derecha, el par del motor más el par del resorte.*

"El resorte, en la ecuación (15), tiene el ángulo de reposo en cero. Derivado respecto del ángulo queda k por q."

$$
\frac12 k_{1f} q_1^2 + \frac12 k_{2f} q_2^2 + \frac12 k_{3f} q_3^2
$$

*Es la energía que guarda el resorte de cada articulación. El reposo está en ángulo cero: al alejarse, el resorte empuja de vuelta.*

"La disipación de Rayleigh es la ecuación (17). En la ecuación (18) esa función entra derivada respecto de la velocidad, y eso es c por q punto. La ecuación (19) no la desarrolla."

$$
\mathcal{D} = \frac12 c_{1f}\dot{q}_1^2 + \frac12 c_{2f}\dot{q}_2^2 + \frac12 c_{3f}\dot{q}_3^2
$$

*Es la energía que el amortiguador disipa al moverse. Quieto, no aporta. En movimiento, frena.*

$$
\frac{d}{dt}\frac{\partial L}{\partial \dot{q}_i} - \frac{\partial L}{\partial q_i} + \frac{\partial \mathcal{D}}{\partial \dot{q}_i} = \tau_i
$$

*Es Lagrange con el amortiguador incluido. Las dos primeras partes salen de la energía. La tercera es la fricción, y el resultado es el par de esa articulación.*

"En el script el resorte y el amortiguador pasan al lado del motor."

$$
\tau = D\ddot{q} + C\dot{q} + G + k\,q + c\,\dot{q}
$$

*Es la misma ecuación, escrita como el par que el motor tiene que entregar: inercia, Coriolis, peso, resorte y amortiguador.*

En pantalla: sección `%% 7. Par del motor`, líneas 125 a 133. Las ecuaciones (19), (15) y (17) no están escritas como código: están en el comentario de las líneas 126 a 130. La línea que se señala al cerrar este tramo es la 133, `tau = D * qdd + C * qd + G + k .* q + c .* qd`. No la escribas en la ventana de comandos.

### 9:30 a 12:00. Los números

"La postura de comprobación es la del parcial. En grados, cerca de veintitrés, cuarenta y menos cuarenta y seis. No es una postura del paper."

$$
q = \begin{bmatrix} 0.4 \\ 0.7 \\ -0.8 \end{bmatrix}\ \mathrm{rad}
$$

*Es la postura en la que se comprueba el modelo. Sirve para tener un número, no es una medición del banco.*

"Con velocidad y aceleración en cero, el par es ge más k por q."

$$
\dot{q} = 0,\quad \ddot{q} = 0, \qquad \tau = G + k\,q = \begin{bmatrix} 0.664 \\ 1.916 \\ -1.148 \end{bmatrix}\ \mathrm{N\cdot m}
$$

*El brazo está quieto, así que inercia, Coriolis y amortiguador valen cero. El par que queda es el peso más el resorte.*

"De, en esa postura, se lee casilla por casilla. Tiene que salir simétrica."

$$
D = \begin{bmatrix} 0.0248 & 0 & 0 \\ 0 & 0.0298 & 0.0068 \\ 0 & 0.0068 & 0.0030 \end{bmatrix}\ \mathrm{kg\cdot m^2}
$$

*Es la inercia en esa postura. La diagonal es lo que cuesta acelerar cada articulación. Los términos de afuera acoplan una con otra, y la matriz tiene que ser simétrica.*

$$
G = \begin{bmatrix} 0 \\ 0.754 \\ 0.180 \end{bmatrix}\ \mathrm{N\cdot m}
$$

*Es el par del peso. En la primera articulación es cero, porque ese eje es vertical y girarlo no sube ni baja ninguna masa.*

"La última línea usa una velocidad de ejemplo, para que Coriolis y el amortiguador no queden en cero. Esa velocidad no es un dato del banco. El número que imprima MATLAB se lee tal cual, componente por componente."

$$
\dot{q} = \begin{bmatrix} 0.2 \\ -0.1 \\ 0.3 \end{bmatrix}\ \mathrm{rad/s}
$$

*Es una velocidad de ejemplo. Hace visibles Coriolis y el amortiguador. No es una medición del banco.*

En pantalla: primero la sección `%% 8`, líneas 135 a 164, el tiempo de decir cuál es la postura (`qn`, línea 139) y cuál es la velocidad de ejemplo (`moviendo`, línea 147). Después haz clic en la ventana de comandos. El texto ya está ahí, de la corrida anterior. Léelo de arriba hacia abajo: error de la punta, `D`, `G`, par en reposo, par con velocidad y la línea de `D simetrica`. No escribas esos nombres otra vez. Si la ventana está vacía, corre el archivo de nuevo y espera a que termine.

Cierre, en una frase: "Con esto el brazo de tres grados de libertad queda con el mismo modelo que la clase usa para pasar al control: D, C, G y el par. Los k y los c quedan con el valor de la Tabla 2 y sin unidad impresa."

## Si preguntan

La postura 0.4, 0.7, −0.8 rad sirve para comprobar. En el paper, el movimiento con el que validan la dinámica es otro: q2 de 90° a 16°, q3 de 0° a −45° y q1 de 0° a −43°.

El brazo del paper flexiona. Ellos concentran esa flexión en un resorte y un amortiguador por articulación. Este script hace esa versión, con la cadena rígida del curso. La rigidez medida es 1.66 y el amortiguamiento supuesto es 1.3. La unidad no está en el PDF.

I1xx es 2.47 por 10 a la menos 4. En la tabla, el 3 de la columna de al lado se pega a la cifra si uno lee rápido.

El modelo de dos grados de libertad de Maldonado es el ejemplo con el que la clase aprendió Lagrange. El manipulador de este video es el de tres grados de libertad del paper elegido.
