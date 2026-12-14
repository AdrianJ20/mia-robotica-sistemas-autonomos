# Manual: correr la fase 1 en MATLAB Online

Esta guía lleva paso a paso desde bajar los archivos hasta comprobar que MATLAB imprime lo que tiene que imprimir. Al final queda la salida guardada y las cinco figuras listas para el informe.

Tiempo: unos 15 minutos la primera vez.

## 1. Qué hace falta

- Una cuenta de MathWorks con licencia de MATLAB (la de la universidad o la propia). Se entra en <https://matlab.mathworks.com>.
- Un navegador. No hace falta instalar nada.
- Para `simular_fase1` **no hace falta ningún toolbox**.
- Para el modelo simbólico del video (`modelar_3gdl.m`, sección 7) hace falta **Symbolic Math Toolbox**. Para comprobar que la cuenta lo tiene, escribe en la ventana de comandos:

  ```matlab
  license('test', 'Symbolic_Toolbox')
  ```

  Tiene que responder `ans = 1`.

## 2. Bajar los archivos

Hay dos caminos. Elige uno.

**Desde GitHub**

1. Abre el repositorio del grupo. Si el PR de la fase 1 todavía no está aceptado, abre la rama `final/fase1-dinamica` del fork que lo propone.
2. Botón verde **Code** → **Download ZIP**.
3. Descomprime el ZIP en tu computadora.

**Desde un clon local**

Si ya tienes el repositorio clonado, actualízalo (`git pull`) y usa esa carpeta.

En los dos casos, los archivos que importan están en `trabajo-final/matlab/`. Son **nueve** archivos `.m`:

| Archivo | Para qué sirve |
| --- | --- |
| `simular_fase1.m` | El script que se corre. Hace las seis comprobaciones |
| `parametros_final.m` | Datos de la Tabla 2 del paper |
| `modelo_dinamico.m` | Calcula D, C y G |
| `par_motor.m` | Dinámica inversa: el par que tiene que hacer el motor |
| `aceleracion.m` | Dinámica directa: la usa `ode45` |
| `energia_total.m` | Energía cinética + gravitatoria + resortes |
| `quintica.m` | Trayectoria articular quíntica |
| `punta_robot.m` | Posición de la punta, ecuaciones (6)–(8) |
| `modelo_paper.m` | La M y la G tal como las imprime el paper, para el contraste |

## 3. Subirlos a MATLAB Online

> **Ojo:** el parcial también tiene una carpeta `matlab/`. Para no mezclar archivos, la fase 1 va en una carpeta propia que se llama `final`.

1. Entra en <https://matlab.mathworks.com> y abre MATLAB.
2. En la ventana de comandos, crea la carpeta y entra en ella:

   ```matlab
   mkdir final
   cd final
   ```

3. En el panel **Current Folder** (a la izquierda) ya tiene que verse la carpeta `final` vacía.
4. Sube los nueve `.m`: arrástralos desde tu computadora al panel **Current Folder**, o usa el botón **Upload** de la pestaña **Home**.
5. Comprueba que están todos:

   ```matlab
   ls *.m
   ```

   Tienen que aparecer los nueve nombres de la tabla.

6. Comprueba que MATLAB encuentra las funciones en esta carpeta:

   ```matlab
   which modelo_dinamico
   ```

   La respuesta tiene que terminar en `/final/modelo_dinamico.m`.

## 4. Ejecutar

Primero activa el registro de la ventana de comandos, para que la salida quede guardada en un archivo:

```matlab
diary salida_fase1.txt
simular_fase1
diary off
```

También puedes abrir `simular_fase1.m` y apretar **Run**, pero así no queda el registro.

Tarda de unos segundos a un minuto: `ode45` corre con tolerancias exigentes. Al terminar se abren cinco figuras (en MATLAB Online aparecen en la pestaña de figuras) y la ventana de comandos cierra con `Figuras guardadas en figuras/`.

## 5. Qué tiene que imprimir

Compara sección por sección. Los números de la izquierda tienen que coincidir en las cifras que se muestran. Donde dice «del orden de», lo que importa es el exponente.

**1. Forma cerrada contra el simbólico**

```text
    0.0248         0         0
         0    0.0298    0.0068
         0    0.0068    0.0030
   max |D - D simbolico|     = 4.4e-05 kg m^2 (el simbolico imprime 4 decimales)
   G = [ 0.0000  0.7542  0.1800] N m, max |dif| = 2.5e-04
   par en reposo = [ 0.6640  1.9162 -1.1480] N m, max |dif| = 2.5e-04
```

Las diferencias de 1e-04 y 1e-05 son normales: el simbólico se comparó con 3 o 4 decimales.

**2. Antisimetría de Ḋ − 2C**

```text
2. max |N + N'| con N = Dpunto - 2C, 20 estados = ...
```

El número tiene que ser menor que `1e-15`. Si sale grande (por ejemplo `1e-03`), C está mal.

**3. Conservación de la energía**

```text
3. Conservacion: E inicial = 2.740616 J, deriva relativa maxima = ...
```

`E inicial` tiene que ser `2.740616`. La deriva relativa tiene que ser menor que `1e-6`. Es la prueba más fuerte de que D, C y G están bien juntas.

**4. Respuesta libre amortiguada**

```text
4. Amortiguado: E de 2.7406 J a 0.1987 J, max aumento entre pasos = ...
```

La energía baja de `2.7406` a cerca de `0.1987` J. El «max aumento» tiene que ser negativo o prácticamente cero (por debajo de `1e-8`): con el amortiguador la energía no puede subir.

**5. Movimiento del ensayo del paper**

```text
5. Movimiento del paper, 2 s
   par inicial = [ 0.000  2.608  0.000] N m
   par final   = [-1.246  1.344 -1.146] N m
   max |tau|   = [ 1.707  2.608  1.600] N m
   par inverso y vuelta por ode45: max |q - q ref| = ...
```

Los tres pares tienen que coincidir. El último error tiene que ser menor que `1e-6` rad.

**6. Contraste con el paper**

```text
6. Contraste con el paper en q = (0.4, 0.7, -0.8) rad
   CoM en M del paper: 0.447 y 0.365 m (eslabones de 0.29 y 0.24 m)
   max |M paper - forma cerrada con CoM en l + X| = ...
   max |G paper - forma cerrada con CoM en l|     = ...
   diag D: nuestra = [0.0248 0.0298 0.0030], paper = [0.0796 0.0991 0.0204] kg m^2
   G:      nuestra = [0.000 0.754 0.180], paper = [0.000 1.134 0.346] N m
   movimiento del paper: max |tau nuestro - tau paper| = [0.077 0.581 0.220] N m
```

Las dos líneas con `...` tienen que ser menores que `1e-15`. Eso prueba que el álgebra del paper es la nuestra con otro centro de masa (ver la sección «Contraste con el modelo del paper» del `LEEME.md`).

### Si algo no coincide

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| `Unrecognized function or variable 'modelo_dinamico'` | MATLAB no está parado en `final` | `cd final` y volver a correr |
| Falta alguno de los nueve archivos en `ls *.m` | Se subió incompleto | Subir el que falta |
| `which` apunta a otra carpeta (por ejemplo la del parcial) | Hay una función con el mismo nombre en el path | `cd final`; si sigue, `restoredefaultpath` |
| Sección 1 con diferencias mayores que `1e-3` | Se editó `parametros_final.m` | Volver a bajar el archivo del repositorio |
| Sección 2, 3 o 6 con números grandes | Se editó `modelo_dinamico.m` o `modelo_paper.m` | Volver a bajar los archivos |
| Error en `exportgraphics` | Versión de MATLAB anterior a R2020a | MATLAB Online siempre está actualizado; en una instalación vieja, cambiar `exportgraphics` por `saveas` |
| Algún PNG pesa 0 bytes en tu computadora | Se cortó la descarga | Bajar ese PNG otra vez, de a uno. Antes de subirlo, revisar que pese decenas de KB |
| Las figuras salen con fondo negro | Tema oscuro de MATLAB y un script anterior a este manual | Bajar el `simular_fase1.m` actual, que exporta con tema claro, y volver a correr |

Si después de eso algo sigue sin coincidir, avisa al grupo con el número de la sección y pega `salida_fase1.txt`.

## 6. Bajar los resultados

En **Current Folder**, dentro de `final`, ahora hay:

- `salida_fase1.txt`: todo lo que se imprimió.
- `figuras/`, con cinco PNG:

| Figura | Qué muestra |
| --- | --- |
| `f1_01_energia_conservada.png` | Deriva de la energía sin amortiguador ni par |
| `f1_02_respuesta_libre.png` | Ángulos y energía con el amortiguador de la Tabla 2 |
| `f1_03_movimiento_paper.png` | Referencia, simulación y par en el ensayo del paper |
| `f1_04_punta_paper.png` | Camino 3D de la punta en ese ensayo |
| `f1_05_contraste_paper.png` | Par con nuestro modelo y con el modelo impreso |

Para bajarlos: clic derecho sobre el archivo o la carpeta → **Download**. Después revisa en tu computadora que cada PNG pese decenas de KB; si alguno pesa 0 bytes, bájalo otra vez.

Para dejarlos en el repositorio, copia el PNG a `trabajo-final/matlab/figuras/` y el texto de `salida_fase1.txt` a `trabajo-final/matlab/salida.md`, como se hizo en el parcial.

## 7. El modelo simbólico del video

`trabajo-clase/modelo-3gdl/modelar_3gdl.m` deriva D, C y G en simbólico. Es el que se explica en el video (`como-hacer-el-video.md`), y la fase 1 se compara contra sus números.

1. Comprueba que tienes Symbolic Math Toolbox (sección 1).
2. Si estás dentro de `final`, sal de ella y crea otra carpeta:

   ```matlab
   cd ..
   mkdir video
   cd video
   ```

3. Sube `modelar_3gdl.m` a `video`, igual que en la sección 3.
4. Córrelo:

   ```matlab
   modelar_3gdl
   ```

   La primera vez tarda: está derivando la matriz de inercia.
5. Tiene que cerrar con:
   - error de la punta contra (6)–(8) en cero o del orden de `1e-16`;
   - `D` igual a la de la sección 1 de arriba;
   - `G` = `0`, `0.754`, `0.180`;
   - par en reposo = `0.664`, `1.916`, `-1.148`;
   - `D simetrica: max |D-D'| = 0`.

Si el par en reposo sale `1.2`, `2.854`, `-2.22`, es la versión vieja del archivo, la que tenía el error de la rigidez `k`. Baja la versión corregida (PR #3).
