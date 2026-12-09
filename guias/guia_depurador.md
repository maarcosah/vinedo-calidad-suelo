# Guía del depurador de VS Code (Parte C)

Esta guía acompaña a la **Parte C del enunciado**. Tiene dos bloques:

- **Bloque guiado:** los errores sembrados en el componente (ya los conoces del enunciado).
- **Bloque avanzado:** cuatro ejercicios con `ejercicios/practica_depurador.py` donde aprendes a **parar la ejecución justo cuando te interesa**, en lugar de pulsar F10 cien veces.

> 🎯 Regla de oro: **no uses `print` para investigar.** Pon un punto de parada, mira el estado y avanza con control.

---

## 1. Las herramientas del depurador

| Herramienta | Qué hace | Cómo se usa |
|---|---|---|
| **Breakpoint** (punto de parada) | Detiene el programa **antes** de ejecutar esa línea | Clic en el margen izquierdo (punto rojo) o `F9` |
| **Breakpoint condicional** | Solo se detiene si se cumple una **expresión** | Clic derecho en el punto → *Edit Breakpoint…* → *Expression* |
| **Hit Count** | Solo se detiene **a partir de N visitas** | *Edit Breakpoint…* → *Hit Count* (ej. `>= 50`, `== 51`, `% 10` = cada 10 visitas) |
| **Logpoint** | Escribe un mensaje en la consola **sin parar y sin tocar el código** | Clic derecho en el margen → *Add Logpoint…* → `Iteración {i}` |
| **Breakpoint de excepción** | Se detiene en el momento en que **se lanza** una excepción | Panel *Breakpoints* → marca *Raised Exceptions* |
| **Variables** | Muestra las variables locales y globales; puedes **cambiar su valor** (doble clic) | Panel *Variables* |
| **Inspección (Watch)** | Expresiones que se reevalúan en cada parada | Panel *Watch* → `+` → `acumulado / (i + 1)` |
| **Pila de llamadas (Call Stack)** | Cómo se llegó hasta aquí; clic en un marco para ver **sus** variables | Panel *Call Stack* |
| **Consola de depuración** | Evalúa cualquier expresión con el programa parado | Panel *Debug Console*: `len(resumen)`, `X.shape`… |
| **Panel Breakpoints** | Lista todos los puntos; activar, desactivar y borrar | Panel *Breakpoints* |

### Avance paso a paso

| Botón | Tecla | Qué hace |
|---|---|---|
| **Continue** | `F5` | Sigue hasta el siguiente punto de parada |
| **Step Over** | `F10` | Ejecuta la línea **sin entrar** en las funciones que llame |
| **Step Into** | `F11` | **Entra** en la función llamada en esa línea |
| **Step Out** | `Shift+F11` | Termina la función actual y vuelve al llamador |
| **Restart** | `Ctrl+Shift+F5` | Reinicia la ejecución |
| **Stop** | `Shift+F5` | Detiene el depurador |
| **Run to Cursor** | clic derecho en una línea | Ejecuta hasta esa línea sin poner un breakpoint |

> En portátiles puede que necesites pulsar `Fn` junto a las teclas `F`.

### Cómo escribir las condiciones

La condición es **código Python** que se evalúa en el contexto de esa línea, con sus variables.

| Quieres parar… | Tipo | Condición de ejemplo |
|---|---|---|
| En una iteración concreta | Expression | `i == 50` |
| Cada 10 iteraciones | Expression | `i % 10 == 0` |
| Cuando se alcance la visita n.º 51 | Hit Count | `== 51` (la visita 51 es la iteración `i == 50`, porque `i` empieza en 0) |
| Con un valor en un **diccionario** | Expression | `lectura["parcela_id"] == "P03"` |
| Combinando condiciones | Expression | `lectura["parcela_id"] == "P03" and lectura["humedad_pct"] < 16` |
| Cuando una **clave** exista o falte | Expression | `"P05" in resumen`  ·  `parcela not in resumen` |
| Cuando un valor esté en una **lista** | Expression | `lectura["id"] in resumen["P01"]["alertas"]` |
| Por **longitud** | Expression | `len(ventana_actual) > 0`  ·  `len(resumen) == 2` |
| Por **estado** | Expression | `acumulado > 1000`  ·  `ventana_actual is not None` |
| Cuando algo **falle** | Excepción | *Raised Exceptions* |

⚠️ **Trampas frecuentes**

- Si la condición **tiene un error** (por ejemplo, una variable que aún no existe en esa línea), VS Code se detiene igualmente y muestra el error. Comprueba que las variables existen en esa línea.
- Una condición con `=` en vez de `==` es un error de sintaxis.
- El punto de parada se evalúa **antes** de ejecutar la línea: el valor que ves es el de «justo antes».

---

## 2. Bloque guiado: depuración de los errores sembrados

Es la parte que ya describe el enunciado: ejecutar, anotar el *traceback*, poner un *breakpoint*, avanzar, inspeccionar y corregir. Usa estas herramientas de esta guía, en especial **Variables**, **Watch**, **Consola de depuración** y **Pila de llamadas**.

> 🔎 En el error del `train_test_split`, *la causa no está donde dice el traceback*. Sube por la **pila de llamadas** y compara `X.shape` con `y.shape` en la **Consola de depuración**.

---

## 3. Bloque avanzado: ejercicios de paradas condicionales

Los datos de estos ejercicios son **deterministas** (siempre los mismos): tus respuestas se pueden comparar con las de tus compañeros.

**Cómo lanzarlos:** `Ejecutar y depurar` → *«Ejercicios de depuración (pregunta el nº)»* → elige 1, 2, 3 o 4. (O desde terminal: `python ejercicios/practica_depurador.py --ejercicio 2`).

Las respuestas van en el **apartado 6 del informe** (tabla de depuración avanzada).

### Ejercicio 1 · Paso a paso y parada por número de iteración

La función `litros_acumulados` recorre las lecturas y suma los litros de riego necesarios. **No tiene errores:** el objetivo es aprender a moverte.

1. Pon un breakpoint en la línea `acumulado += deficit * litros_por_punto` y ejecuta. Anota qué valores tienen `i`, `lectura`, `deficit` y `acumulado` en la primera parada.
2. Pulsa `F5` tres veces. ¿Qué cambia entre paradas?
3. **Paso a paso:** quita el breakpoint anterior y pon uno en `deficit = calcular_deficit(...)`.
   - Pulsa `F10` (*Step Over*): ¿dónde queda la ejecución?
   - Reinicia (`Ctrl+Shift+F5`) y pulsa esta vez `F11` (*Step Into*). Entra en `calcular_deficit`; vuelve a pulsar `F11` para entrar en `_redondear`.
   - Mira la **pila de llamadas**: ¿cuántos marcos ves? Escribe sus nombres.
   - Sal con `Shift+F11` (*Step Out*) hasta volver a `litros_acumulados`.
4. Añade **tres expresiones Watch**: `acumulado`, `lectura["humedad_pct"]` y `acumulado / (i + 1)`.
5. **Parada por iteración:** vuelve al breakpoint de `acumulado += ...` y conviértelo en condicional: `i == 50`.
   - ¿Qué valor tiene `acumulado` justo al llegar? ¿Qué lectura es (`lectura`)?
6. Cambia la condición por un **Hit Count**. ¿Qué número hay que poner para parar en la **misma** iteración? Razona por qué no es 50.
7. **Parada por valor:** cambia la condición a `acumulado > 1000`. ¿En qué iteración (`i`) ocurre por primera vez y cuánto vale `acumulado`?
8. **Modificar el estado:** con el programa parado en `i == 50`, haz doble clic sobre `acumulado` en el panel *Variables* y ponlo a `0`. Continúa (`F5` tras quitar el breakpoint). ¿Cuál es el total final? ¿Por qué cambia?

📸 Capturas: la pila de llamadas dentro de `_redondear`, y el editor de la condición `i == 50` con el panel *Variables*.

### Ejercicio 2 · Parada por valor en un diccionario o una lista

`resumen_por_parcela` cuenta las lecturas de cada parcela. **Tiene un error:** al ejecutarlo, las comprobaciones muestran ❌.

1. Ejecútalo sin breakpoints y lee la salida. ¿Qué te sorprende? (Hay 120 lecturas en 6 parcelas.)
2. **Parada por valor en un diccionario:** pon un breakpoint en `datos = resumen[parcela]` con la condición `lectura["parcela_id"] == "P03" and lectura["humedad_pct"] < 16`. ¿Cuál es el `id` de la primera lectura que cumple la condición?
3. **Parada por clave:** cambia la condición a `parcela not in resumen`. ¿Cuántas veces se detiene? ¿En qué lecturas?
4. Cuando se detenga la **segunda** vez (ya existen dos parcelas), ejecuta esto en la **Consola de depuración**:
   ```python
   resumen["P01"] is resumen["P02"]
   id(resumen["P01"]), id(resumen["P02"])
   ```
   ¿Qué observas? Añade también `resumen["P01"] is resumen["P02"]` como expresión **Watch**.
5. **Parada por longitud y contenido de una lista:** condición `len(datos["alertas"]) >= 3`. ¿En qué lectura se detiene por primera vez y de qué parcela es? ¿Es normal que esa parcela ya tenga tres alertas?
6. Explica en una frase **cuál es el error** y **corrígelo**. Comprueba que las dos comprobaciones muestran ✅.

📸 Capturas: la consola mostrando el resultado de la comparación `is`, y la condición del punto de parada por valor.

### Ejercicio 3 · Parada por longitud o por estado

`agrupar_en_ventanas` calcula la humedad media de cada ventana de 10 lecturas. El programa la llama **dos veces**. **Tiene un error** que solo aparece en la segunda llamada.

1. Ejecuta sin breakpoints. ¿Qué dice la comprobación?
2. Pon un breakpoint en `ventana_actual.append(...)` con la condición `i == 0 and len(ventana_actual) > 0`.
   - Una ventana **recién creada** debería estar vacía al empezar. ¿Se detiene? ¿En qué llamada? (Mira la **pila de llamadas**.)
3. Con el programa parado, evalúa en la **Consola de depuración**: `ventana_actual` y `agrupar_en_ventanas.__defaults__`. ¿De dónde salen esos datos?
4. **Hit Count:** quita la condición y usa un Hit Count en esa misma línea para parar **justo en la primera lectura de la segunda llamada**. ¿Qué número es? (Pista: la primera llamada procesa 25 lecturas.)
5. Explica **por qué** ocurre: *¿cuándo evalúa Python el valor por defecto de un parámetro?* Corrígelo y comprueba que sale ✅.

📸 Capturas: el panel *Variables* con `ventana_actual` no vacía al empezar la segunda llamada, y la pila de llamadas.

### Ejercicio 4 · Excepciones y puntos de registro (logpoints)

`convertir_lecturas` pasa a número la humedad que viene como texto. Algunas filas llegan rotas. **Falla con una excepción.**

1. Ejecuta con el depurador. Se detiene en la excepción. Anota la línea y el mensaje.
2. En la **pila de llamadas**, haz clic en el marco `convertir_lecturas`. ¿Cuánto valen `i` y `fila`?
3. Abre el panel **Breakpoints** y marca **Raised Exceptions**. Reinicia y pulsa `F5` repetidamente: **cada vez que se lance la excepción** se detendrá. Anota el `id` de cada fila que falla.
4. **Logpoint:** pon un *Logpoint* en la línea `humedad = a_float(...)` con el mensaje `Procesando fila {fila["id"]} · humedad={fila["humedad_pct"]}`. Ejecuta y mira la **Consola de depuración**: sin parar el programa, localiza las filas problemáticas. ¿En qué se diferencia de poner un `print`?
5. **Corrige** `convertir_lecturas` para que rechace las filas rotas y siga con las demás (debe devolver sus `id` en `rechazadas`). Comprueba que sale ✅.

📸 Capturas: el panel *Breakpoints* con *Raised Exceptions* marcado y la salida del logpoint en la consola.

---

## 4. Evidencias de esta parte

| Id | Qué debe verse | Obligatoria |
|---|---|---|
| C1 | *Traceback* de cada error de ejecución (C1a, C1b…) | ✔ |
| C2 | Depurador detenido en el error engañoso (*Variables* + *Pila de llamadas*) | ✔ |
| C3 | Otras dos capturas del depurador en puntos de parada de C1 | ✔ |
| C4 | Pila de llamadas dentro de `_redondear` (Ejercicio 1) | ✔ |
| C5 | Condición `i == 50` y panel *Variables* (Ejercicio 1) | ✔ |
| C6 | Parada por valor en diccionario/lista y comprobación `is` (Ejercicio 2) | ✔ |
| C7 | Parada por longitud/estado (Ejercicio 3) | ✔ |
| C8 | *Raised Exceptions* y logpoint (Ejercicio 4) | ✔ |

## 5. Preguntas de reflexión (para el informe)

1. ¿Cuándo es mejor un punto de parada **condicional** que uno normal? ¿Y un **Hit Count**? ¿Y un **logpoint**?
2. Un bucle de 10 000 iteraciones falla en la iteración 7 342. ¿Cómo la localizarías con el depurador sin pulsar F10 miles de veces?
3. Con `"justMyCode": true` en `launch.json`, *Step Into* sobre una función de `pandas` no entra en su código. ¿Cuándo te interesaría poner `false`? ¿Qué inconveniente tiene?
