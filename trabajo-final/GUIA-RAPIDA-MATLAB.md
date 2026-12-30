# Guía rápida: correr todo en MATLAB Online

Tiempo: unos 15 minutos. El detalle de cada script está en [`MANUAL-MATLAB.md`](MANUAL-MATLAB.md).

## 1. Subir los archivos

1. Entra en <https://matlab.mathworks.com> con la cuenta de la universidad y abre MATLAB.
2. Arrastra `matlab_final.zip` al panel **Files** (o **Current Folder**), a la izquierda.
3. En la ventana de comandos:

   ```matlab
   unzip('matlab_final.zip', 'final_matlab')
   cd final_matlab
   ```

El ZIP contiene los `.m` de `trabajo-final/matlab/`. Se genera desde la raíz del repositorio con:

```text
git archive --format=zip -o matlab_final.zip HEAD:trabajo-final/matlab
```

## 2. Comprobar que hay Simulink

```matlab
ver simulink
```

Tiene que aparecer una línea con `Simulink` y su versión. Si no aparece, la cuenta no lo incluye: los demás scripts funcionan igual y solo falla el último.

## 3. Ejecutar todo

```matlab
correr_todo
```

Ejecuta los siete scripts seguidos. Se abren y se cierran figuras, y al final queda abierto el robot en Simulink. No hay que tocar nada mientras corre. Si un script falla, sigue con el siguiente.

Al terminar imprime un resumen como este:

```text
===== RESUMEN =====
simular_fase1                    OK         .. s
simular_fase2_control            OK         .. s
simular_fase4_discreto           OK         .. s
simular_fase4_tres_puntos        OK         .. s
simular_fase4_tabla_clase        OK         .. s
simular_fase4_estacionamiento    OK         .. s
simular_fase4_simulink           OK         .. s
```

Las fases 1 y 2 ya se ejecutaron en MATLAB el 14 de diciembre de 2026. Los cinco scripts de la fase 4 todavía no, así que un `ERROR` ahí es posible.

## 4. Comparar los números

Están en la ventana de comandos y en `resultado_matlab.txt`. Puede cambiar el último decimal.

| Script | Qué mirar | Valor esperado |
| --- | --- | --- |
| `simular_fase4_discreto` | Radio espectral a 1 ms: PD + G / par calculado / PID | 0.9968 / 0.9683 / 0.9749 |
| `simular_fase4_tres_puntos` | Error al soltar en B y en C con PID (mm) | 0.0663 y 0.0652 |
| `simular_fase4_tabla_clase` | Volante en x = 60, phi = 80 | -41.94 grados |
| `simular_fase4_estacionamiento` | Columna `Exito` | 1 en los cuatro inicios |
| `simular_fase4_simulink` | Error al soltar en B y en C (mm) | 0.0663 y 0.0652 |

## 5. Mostrar que la cara activa el robot

1. Abre `control_monoarticular.slx`.
2. Pulsa **Run**: el brazo va de A (home) a B y a C.
3. Doble clic en el bloque **Cara reconocida**, cambia el valor a `0` y pulsa **Run**: el brazo se queda en home.
4. Vuelve a poner `activar`.

Con la foto de una persona, `python/activar_robot.py` escribe ese 1 o 0 en `activacion.txt`. Los pasos están en la sección 13 del manual.

## 6. Bajar los resultados

```matlab
zip('resultados.zip', {'resultado_matlab.txt', 'control_monoarticular.slx', 'figuras'})
```

Clic derecho sobre `resultados.zip` → **Download**. Si Simulink falló, quita `'control_monoarticular.slx'` de la lista.

## Si algo falla

| Mensaje | Qué hacer |
| --- | --- |
| `Unrecognized function or variable 'correr_todo'` | Falta entrar a la carpeta: `cd final_matlab`. Comprueba con `ls *.m` |
| `new_system` no se reconoce, o falta la licencia de Simulink | La cuenta no incluye Simulink; prueba con la de otro integrante |
| La sesión se cerró por inactividad | Vuelve a entrar, `cd final_matlab` y ejecuta solo los que faltan, por su nombre |
| Cualquier otro `ERROR` | Baja `resultado_matlab.txt`: tiene el mensaje completo y la línea |
