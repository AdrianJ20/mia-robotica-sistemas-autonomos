# Transcripciones

Leídas: clases 1 a 8, y `tips-trabajo-parcial-final.txt`. También `mia-ro-sis-au-11.txt` y `mia-ro-sis-au-12.txt`, que son el mismo archivo byte a byte, y `mia-ro-sis-au-13.txt` y `mia-ro-sis-au-14.txt`, que sí son dos clases distintas. No se abrió `videos/`. Lo que el docente pide del parcial y del final está en `05-como-pide-el-profesor.md`. El modelo del parcial es Ramzy et al. (2024), en `03-modelo.md`.

## Lo que la clase 2 ya cierra

La directa del G1. \(L_1=75\) mm y la segunda distancia \(100\) mm. En home el brazo apunta a \(x\) y esa coordenada es 175. La pizarra escribe \(z=-d_3\) porque la prismática solo toma valores negativos. El producto de Denavit–Hartenberg imprime \(z=+d_3\); para igualar al programa, él pone el menos. El orden del algoritmo es rotación en \(z\), traslación en \(z\), traslación en \(x\) y rotación en \(x\).

La primera articulación, ya corregida, va de \(-135^\circ\) a \(135^\circ\). \(d_3\) va de \(-100\) a \(0\). El rango de la segunda no queda cerrado en la transcripción.

No da metros del antropomórfico. Dice que masas, centros de masa e inercias los trae el paper, o un CAD, y que en esta parte no se calculan.

## Lo que la clase 3 ya cierra

El caso de estudio de los trabajos es un antropomórfico. Lo dice al cierre: suele pedir antropomórficos, y en esa clase explicó el de 3 grados de libertad. No da los metros de ese ejemplo.

La inversa de ese brazo, en la diapositiva, es geométrica. Con la trama arriba y sin columna, \(\theta_1 = \operatorname{atan2}(p_y, p_x)\) y el codo se resuelve en el plano \(R\)–\(z\). Codo arriba y codo abajo son los dos signos del seno. No da metros de ese robot.

En el SCARA del G1, \(d_3 = p_z\) cuando la trama coincide con el manual, y la prismática solo admite valores negativos. Los 75 y 100 son de ese G1.

## Lo que la clase 4 ya cierra

El signo de \(z\) del RRP. Las dos escrituras son las que él mismo da: \(z = d_3\) con \(d_3\) negativo, o \(z = -d_3\). Al derivar usa \(\dot z = -\dot d_3\). Eso es el brazo de la práctica, no el antropomórfico. En Ramzy et al. (2024), \(p_z\) suma \(l_1\).

La singularidad del jacobiano de 3 grados de libertad del RRP. \(\det J = -L_1 L_2 \sin\theta_2 = 0\) cuando \(\theta_2 = 0 \pm n\pi\). \(\theta_2 = 0\) lo muestra como el borde exterior del área de trabajo. Distingue ese borde, donde se pierde un grado de libertad, de las singularidades de adentro, donde las velocidades articulares se van al infinito. La singularidad de muñeca alineada con la primera articulación la menciona y la deja para después.

## Lo que la clase 7 ya cierra

El control de posición en el espacio cartesiano: pseudoinversa del jacobiano, matriz diagonal y error en \(x, y, z\), con tangente hiperbólica sobre el error. El de trayectoria agrega la derivada de la trayectoria. La integración es Euler hacia adelante. El ejemplo con el que lo corre es de cuatro rotativas; la ganancia \(7\), el paso \(0{,}1\) y la consigna \(0{,}5\), \(-0{,}3\), \(-0{,}5\) son de esa demostración, no del brazo de Ramzy.

## Lo que la clase 8 ya cierra

La exposición del parcial dura como máximo 25 minutos. Ese día es solo evaluación. Al entrar a la sala tiene que estar todo proyectado y tienen que estar todos los integrantes.

## Lo que la clase del PD con precompensación ya cierra

`mia-ro-sis-au-11.txt` y `mia-ro-sis-au-12.txt` son la misma grabación. El tema es control de movimiento: PD con precompensación, sobre una trayectoria articular, no sobre un solo punto. El modelo sigue siendo \(M\), \(C\) y \(G\). La precompensación usa \(q_d\), \(\dot q_d\) y \(\ddot q_d\) de los interpoladores. El lazo abierto, dice, no corrige una perturbación; el PD cierra el lazo.

El ejemplo numérico es el brazo de 2 grados de libertad de la clase anterior, no el de Ramzy. Los valores que lee (\(K_g = 80{,}5857\), \(K_M = 0{,}6705\), \(K_p = 785\), \(K_b = 250\)) son de esa demostración. Dice que esta es la última clase de control y que la siguiente entra la parte de inteligencia artificial. Con este grupo el curso termina una semana después, porque faltó una clase.

La asignación de esa noche es el modelo dinámico del manipulador de 3 grados de libertad escogido. Video de 10 a 15 minutos. Solo lo sube un integrante. Pide \(M\), \(C\) y \(G\) en simbólico, sin datos todavía. El título que dicta es «Modelo Dinámico, Tres Grados de Libertad», el paper del grupo, simbólico. Si al paper le faltan los tensores, dice que se puede asumir el centro de masa en el centro y completar la diagonal. Eso lo dice en la sala, después de pedir el modelo simbólico.

## Lo que la clase de visión ya cierra

`mia-ro-sis-au-13.txt` empieza a mitad de frase. El arranque de esa clase no está en el archivo. Lo que sí está: recapitula el factor de aprendizaje, 0,1, 0,01 y, en el peor caso, 0,001, y dice que valores más chicos distorsionan el modelo. La parada del entrenamiento la pone en el error relativo de la función de costos, no en cada peso.

Después entra a lo que llama redes convolucionales, aplicado al reconocimiento de caras del grupo. El preproceso que muestra es escala de grises, mismo tamaño, recorte de la cara y paso a monocromático. El fondo de la foto, dice, tiene que ser blanco. El 40 por 30 y el vector de 1200 entradas son de su demostración. El 1750 de la barbilla lo tanteó en esa foto. El umbral que termina usando es 0,99, después de haber dicho 0,85, 0,90 y 0,95. Cada persona es una salida: con cuatro personas, la salida es la identidad de 4 por 4. Dice que se pueden usar paquetes ya hechos, y también otra técnica, incluido el aprendizaje por refuerzo, si en la exposición explican qué hay detrás del código. El movimiento, cuando la cara se reconoce, se queda en el PID no lineal de control de posición.

Esa noche la foto no es la actividad del día: es parte del trabajo final. Al cierre abre salas y pide que cada grupo le diga qué técnica va a usar para el reconocimiento. Esa técnica, dice, ya no se cambia.

En la segunda mitad empieza redes dinámicas e identificación de un motor. Dice que el grupo hará la identificación con el modelo dinámico que ya tiene, y que esa identificación sí la van a utilizar. Los números del motor, el paso 0,0075 y el saturador de 24 V son de ese ejemplo.

## Lo que la clase de identificación y lógica difusa ya cierra

`mia-ro-sis-au-14.txt` termina la identificación con la red dinámica, que en la bibliografía, dice, aparece como red recurrente, y entra a lógica difusa. El ejemplo es el estacionamiento de retaguardia de un robot móvil. Los rangos que lee, \(x\) de 0 a 100 con centro en 50, \(\phi\) de \(-90^\circ\) a \(270^\circ\) y el timón de \(-30^\circ\) a \(30^\circ\) o de \(-60^\circ\) a \(60^\circ\), son de esa demostración. Pide particiones en número impar, simétricas y con traslape. La tabla de inferencias la llena el grupo, con su criterio.

Sobre la semana, el audio no cierra un solo número. Dice «hasta la semana 15, estamos la semana 16», después cuenta y dice semana 14, y aclara que la clase pasada fue visión con redes convolucionales.

El trabajo final lo dicta en dos puntos. El reconocimiento de la foto de un integrante activa al manipulador de 3 grados de libertad. El brazo va a tres puntos del área de trabajo, A, B y C, con control de posición, no con una trayectoria. Los tres puntos son los mismos para cualquier integrante. Recomienda, sin obligar, que A sea el home. La foto no se coloca en uno de esos puntos: solo dispara el movimiento. En la exposición pide las ganancias del control de posición de A a B y de B a C. Si entra una foto que no es de un integrante, el robot no se mueve. El segundo punto es llenar la tabla de inferencias para que el robot móvil se estacione; en la exposición él va a pedir valores, también en los límites, y eso va también en el informe. Quiso meter la identificación y dice que la vio muy extensa: deja esos dos puntos.

El modelo, dice, puede ir en MATLAB o en Python. El PID no lineal lo quiere en Simulink, porque ahí se ve el movimiento. Si el grupo trabaja en Python, la señal de activación igual entra a Simulink. Pide agregar un bloque de cinemática directa con MATLAB Function, para ver el paso de A a B y de B a C. Sube el trabajo final a Información general. La rúbrica, dice, está en el sílabo, y la va a subir también aparte.

Sobre la fecha, un estudiante pregunta si la entrega es el martes siguiente. Él dice que no, que falta una clase, que no es este martes y que es el siguiente todavía. El estudiante dice 5 de enero y él responde que sí, y repite cinco.

## Lo que sigue abierto

1. El correo corporativo. Pide que no le escriban al personal, y el audio no dice la dirección.
2. Si en la exposición se defiende el control cartesiano, el punto a punto articular, o los dos. El script trae los dos. La clase 6 deja la elección. La clase 7 explica el cartesiano y dice que el de trayectoria es la misma idea con otra ley.
3. La singularidad de adentro que la clase 4 anuncia para el RRP y no calcula. En este antropomórfico, \(A = 0\) (punta en el eje de \(q_1\)) es la que el jacobiano sí deja en cero con \(\sin q_3 \neq 0\).
