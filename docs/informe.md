# Informe de la práctica UD3 · Calidad del suelo en viñedos

**Módulo 5149 · Desarrollo de componentes software para sistemas de aprendizaje automático**

**Autor:** Marcos Álvarez Herrezuelo · **Repositorio:** <https://github.com/maarcosah/vinedo-calidad-suelo> · **Versión final:** v0.2.0 · **Fecha:** 09/12/2026

**Índice:** 1. Entorno de ejecución · 2. Parte A, prototipo en Colab · 3. Parte B, entornos aislados · 4. Parte C, depuración · 5. Parte D, imágenes con Pillow · 6. Parte E, pruebas · 7. Parte F, documentación · 8. Parte G, empaquetado y distribución · 9. Parte H, Git · 10. Conclusiones · Anexo, informes de pruebas incorporados.

Todos los resultados usan **2000 registros y semilla 42**. Las capturas de terminal son la salida real de los comandos indicados en su título (la ruta de usuario aparece como `C:\Users\usuario`); las del navegador están hechas con Playwright sobre los informes generados.

## 1. Entorno de ejecución

| Dato | venv + pip | uv |
|---|---|---|
| Sistema operativo | Windows 11 Pro (10.0.26300) | Windows 11 Pro (10.0.26300) |
| Versión de Python | 3.12.10 | 3.14.7 |
| pandas · numpy · scikit-learn | 3.1.2 · 2.5.5 · 1.10.0 | 3.1.2 · 2.5.5 · 1.10.0 |
| matplotlib · seaborn · pillow | 3.11.2 · 0.13.2 · 13.0.0 | 3.11.2 · 0.13.2 · 13.0.0 |
| pytest · pytest-cov · pytest-bdd | 9.2.0 · 7.1.0 · 9.0.1 | 9.2.0 · 7.1.0 · 9.0.1 |

Versiones en Colab (17/12/2026): **Python 3.13.18** · numpy 2.4.6 · pandas 2.2.3 · matplotlib 3.10.0 · seaborn 0.13.2 · scikit-learn 1.6.1 (figura A1c).

¿Coinciden con las locales y por qué importa? **No**: en local tengo pandas 3.1 y scikit-learn 1.10, bastante más nuevas que las de Colab (pandas 2.2 y scikit-learn 1.6), y también cambia Python (3.12 en el `venv`, 3.13 en Colab). Se nota en los resultados: con los mismos datos y la misma semilla, el bosque da en Colab MAE 2,2478 y R² 0,830, y en local MAE 2,2400 y R² 0,831. La diferencia es pequeña, pero existe, porque la implementación del bosque cambia entre versiones de scikit-learn. Importa porque un mismo código puede comportarse distinto entre versiones: lo he visto en esta práctica, donde pandas 3 avisa de que `DatetimeIndex.dayofyear` está obsoleto (en pandas 2 no avisa) y he tenido que cambiarlo por `day_of_year`. Si no fijo las versiones (con `requirements.lock.txt` o `uv.lock`), dentro de unos meses los resultados podrían no reproducirse o el código podría dejar de funcionar.

## 2. Parte A · Prototipo en Colab

He completado los 10 TODO del cuaderno (`notebooks/01_prototipo_colab.ipynb`) y he añadido debajo de cada pregunta una celda con mi respuesta.

| Modelo | MAE | RMSE | R² |
|---|---|---|---|
| Media (referencia) | 5,778 | 6,842 | -0,007 |
| Ridge | 5,425 | 6,347 | 0,133 |
| Bosque aleatorio | 2,240 | 2,806 | 0,831 |

Tiempos de entrenamiento del bosque aleatorio (300 árboles) según el entorno:

| Entorno | Núcleos | GPU | `n_jobs=1` (s) | `n_jobs=-1` (s) |
|---|---|---|---|---|
| Local (mi PC) | 12 | NVIDIA RTX 2060 (no la usa) | 1,14 | 0,30 |
| Colab · CPU | 2 | no | 10,06 | 5,72 |
| Colab · GPU | 2 | Tesla T4 (15 GB, no la usa) | 4,06 | 4,82 |

![A1 · Entorno de Colab con CPU y con GPU](capturas/A1_entorno_colab_cpu_gpu.png)

*Figura A1 · Celda de entorno en Colab: primero con entorno CPU (2 núcleos, sin GPU) y después con GPU (la misma CPU de 2 núcleos más una Tesla T4).*

![A1c · Versiones en Colab](capturas/A1c_versiones_colab.png)

*Figura A1c · Versiones de las librerías en Colab.*

![A1 · Entorno local](capturas/A1_entorno_local.png)

*Figura A1b · La misma celda en mi ordenador: 12 núcleos y una GPU que scikit-learn no aprovecha.*

![A2 · Resultados y tiempos](capturas/A2_resultados_y_tiempos.png)

*Figura A2 · Tabla de resultados de los tres modelos y tiempos de entrenamiento de un bosque de 300 árboles, en local. El bosque multiplica por más de seis el R² de Ridge.*

![A2b · Resultados y tiempos en Colab](capturas/A2b_resultados_y_tiempos_colab.png)

*Figura A2b · Lo mismo en Colab: la tabla de resultados y los tiempos con entorno CPU y con GPU.*

![A3 · Humedad frente a índice](capturas/A3_humedad_frente_indice.png)

*Figura A3 · La nube humedad-índice tiene forma de campana: por eso su correlación lineal es -0,004 aunque sea la variable más importante.*

**Conclusiones.**

- **¿Se acelera scikit-learn con la GPU?** No. Los estimadores de scikit-learn se ejecutan en CPU; la T4 no se usa. Aun así, en Colab el entorno «GPU» fue más rápido con `n_jobs=1` (4,06 s frente a 10,06 s): no por la GPU, sino porque esa máquina virtual tiene una CPU más rápida que la del entorno «CPU» gratuito. Es un buen ejemplo de que hay que medir y entender qué se está midiendo. La GPU sirve para redes neuronales (PyTorch, TensorFlow) o para librerías específicas como cuML o XGBoost con GPU.
- **¿Y con más núcleos?** Depende de cuántos haya. Los árboles de un bosque son independientes, así que `n_jobs=-1` los reparte entre núcleos. En mi PC (12 núcleos) pasa de 1,14 s a 0,30 s, unas 3,8 veces más rápido (no 12, porque repartir el trabajo y juntar los resultados tiene un coste). Colab solo da 2 núcleos: en el entorno CPU la mejora fue de ×1,8 (10,06 → 5,72 s), cerca del máximo teórico de ×2, y en el entorno GPU `n_jobs=-1` fue incluso **más lento** (4,06 → 4,82 s), porque con 2 núcleos y un entrenamiento corto el coste de repartir supera la ganancia.
- **¿Por qué rinde peor Ridge?** Porque es un modelo lineal y el índice depende de forma no lineal de las variables: la humedad, el pH y la temperatura entran como campanas de Gauss y la conductividad como una sigmoide. Una recta no puede subir y luego bajar; un árbol sí, porque corta la humedad en tramos.
- **¿Es lineal la relación humedad-índice?** No: el índice es máximo hacia el 27 % de humedad y baja tanto con suelo seco como encharcado. La correlación lineal (-0,004) no lo detecta, pero en las importancias del bosque la humedad pesa un 67 %.
- Las métricas del bosque en el cuaderno ejecutado en local (MAE 2,24 · RMSE 2,8063 · R² 0,8306) son **idénticas** a las del componente ya corregido: es una buena comprobación de que el componente hace lo mismo que el prototipo. En Colab salen MAE 2,2478 · RMSE 2,811 · R² 0,830, por la diferencia de versiones explicada en el apartado 1.

**Preguntas de diagnóstico del cuaderno.**

1. *Reutilizar solo la limpieza:* habría que copiar la celda y adaptarla, porque no es una función importable ni tiene pruebas. En el componente es `preprocesado.filtrar_valores_imposibles`, que se importa y está probada.
2. *Cambiar el rango del pH sin romper nada:* en el cuaderno solo puedo reejecutar y mirar si los números «parecen» razonables. Con el componente ejecuto `pytest` y las pruebas de límites, propiedades y BDD me dicen qué se ha roto.
3. *Reproducir dentro de seis meses:* la semilla fija los datos, pero me faltarían las versiones exactas de Python y de las librerías (Colab se actualiza sin avisar). Lo resuelven `requirements.lock.txt` y `uv.lock`.
4. *Localizar un error en mitad del cuaderno:* el estado depende del orden en que se ejecutaron las celdas, así que hay que reiniciar y avanzar celda a celda. En VS Code uso puntos de parada, la pila de llamadas y la consola de depuración.

## 3. Parte B · Entornos aislados

![B1](capturas/B1_venv_falla_seaborn.png)

*Figura B1 · `verificar_entorno.py` en el `venv` recién creado: falta `seaborn`.*

![B2](capturas/B2_venv_entorno_correcto.png)

*Figura B2 · Tras instalarla y declararla: «Entorno correcto.» con el entorno virtual activo.*

![B3](capturas/B3_uv_falla_seaborn.png)

*Figura B3 · Con `uv sync` vuelve a faltar, porque `pyproject.toml` tampoco la declaraba.*

![B4](capturas/B4_uv_add_seaborn.png)

*Figura B4 · `uv add seaborn` añade la dependencia a `pyproject.toml` (diff) y actualiza `uv.lock`.*

![B5](capturas/B5_interprete_vscode.png)

*Figura B5 · «Python: Select Interpreter» en VS Code: está seleccionado el intérprete del `venv` del proyecto (Python 3.12.10), que también aparece en la barra de estado.*

**Qué falló y cómo lo corregí.** `visualizacion.py` hace `import seaborn`, pero nadie la había declarado: ni en `requirements.txt` ni en `pyproject.toml`. En Colab no se notaba porque ya viene instalada. Con pip la instalé, la añadí a `requirements.txt` (`seaborn>=0.13`) y congelé las versiones exactas con `pip freeze > requirements.lock.txt`. Con uv usé `uv add seaborn`, que la declara en `pyproject.toml` y regenera `uv.lock` en un solo paso. Así la dependencia queda declarada en los tres sitios donde se instala el proyecto: `requirements.txt`, `pyproject.toml` y los dos ficheros lock.

Observación: `regresor.py` también importa `joblib`, que tampoco está declarado; funciona porque es dependencia de scikit-learn, pero lo correcto sería declararlo también (una dependencia transitiva puede desaparecer en una versión futura).

| Aspecto | venv + pip | uv |
|---|---|---|
| Comandos para crear el entorno e instalar | `python -m venv venv`, activar, `python -m pip install -r requirements.txt`, `pip install -e .` | `uv sync` (crea `.venv`, instala dependencias, grupo `dev` y el propio paquete) |
| Fichero de dependencias | `requirements.txt` (+ `requirements-extra.txt`) | `pyproject.toml` (dependencias y grupos) |
| Fichero de versiones exactas («lock») | `requirements.lock.txt` (`pip freeze`, solo para mi Python y mi sistema) | `uv.lock` (universal: guarda la versión adecuada para cada versión de Python) |
| Comando para añadir una librería | `pip install x` y editar a mano `requirements.txt` | `uv add x` (edita `pyproject.toml` y `uv.lock`) |
| Tiempo de instalación desde cero (s) | 72,5 sin caché · 70,3 con caché | 12,1 sin caché · 8,0 con caché |
| Ventajas e inconvenientes que he notado | Viene con Python y todo el mundo lo conoce, pero es lento, hay que acordarse de declarar a mano y el lock no distingue versiones de Python | Unas 6 veces más rápido, declara y bloquea a la vez; pero es otra herramienta que instalar y elige el Python más nuevo que encuentra (3.14) si no lo fijas con `uv python pin` |

![Tiempos](capturas/B6_tiempos_instalacion.png)

*Figura B6 · Tiempos medidos con `Measure-Command`, con y sin caché.*

## 4. Parte C · Depuración

### 4.1 Errores sembrados

| Nº | Mensaje / síntoma | Tipo | Archivo:línea | Causa | Corrección | Commit |
|---|---|---|---|---|---|---|
| 1 | `SyntaxError: expected ':'` | Sintaxis | `datos/repositorio.py:52` | Faltaban los dos puntos al final de `def filtrar_por_parcela(...) -> pd.DataFrame` | Añadir `:` | `244649f` |
| 2 | `ValueError: time data "2024-01-01" doesn't match format "%d/%m/%Y"` | Ejecución (datos) | `datos/repositorio.py:49` | El CSV guarda las fechas en ISO (`AAAA-MM-DD`) y se leían como día/mes/año | `format="%Y-%m-%d"` | `4672333` |
| 3 | `KeyError: "['conductividad'] not in index"` | Ejecución (nombres) | `config.py:9` (salta en `preprocesado.py:42`) | `COLUMNAS_NUMERICAS` decía `conductividad`, pero la columna real es `conductividad_ds_m` | Usar el nombre real | `3b68679` |
| 4 | `ValueError: Found input variables with inconsistent numbers of samples: [1614, 2000]` | Lógica (engañoso) | Salta en `preprocesado.py:73` (`train_test_split`); la causa está en `preprocesado.py:42-44` | `preparar_matriz` hacía `dropna()` sobre `X` pero no sobre `y`: `X` perdía las filas con nulos y `y` no | Eliminar los nulos de `X` e `y` a la vez (mismo índice) | `810a10d` |

**El error «engañoso».** El *traceback* del error 4 apunta a `train_test_split`, dentro de `dividir_y_escalar`, pero esa función está bien: solo recibe datos ya rotos. Lo localicé así: puse un breakpoint en la línea de `train_test_split`, evalué en la consola de depuración `X.shape` → `(1614, 16)` e `y.shape` → `(2000,)`, y en la **pila de llamadas** subí al marco `ejecutar`, donde se llama a `preparar_matriz`. Al poner un breakpoint en `preparar_matriz` vi que `X = df[columnas].dropna()` quitaba 386 filas a `X` mientras que `y = df[OBJETIVO]` conservaba las 2000. La corrección es elegir primero las filas completas (`df[columnas + [OBJETIVO]].dropna()`) y construir `X` e `y` a partir de ellas.

Al terminar, el programa ya no fallaba (R² 0,806), pero seguía teniendo **dos errores silenciosos** que destaparon las pruebas de la Parte E: el filtro de rangos con `&` y la fuga de datos del escalador. Después de corregirlos el R² sube a 0,831.

Como los errores ya están corregidos en `main`, las capturas del depurador (C2 a C8) las hice sobre una copia temporal del repositorio (`git worktree add --detach … 3b68679`), en el estado justo anterior a corregir el error engañoso y los tres ejercicios. En esa copia cambié `console` a `internalConsole` en `launch.json` para que la salida del programa y los logpoints aparezcan en la consola de depuración.

![C1](capturas/C1_tracebacks.png)

*Figura C1 · Los cuatro tracebacks, en orden, y la ejecución final correcta.*

![C2](capturas/C2_depurador_error_enganoso.png)

*Figura C2 · Depurador detenido en la línea de `train_test_split` (donde salta el error engañoso): en Variables y en la consola de depuración, `X` tiene 1614 filas e `y` 2000 (386 de diferencia); la Pila de llamadas muestra que venimos de `ejecutar`.*

![C3](capturas/C3_depurador_otros.png)

*Figura C3 · Dos paradas más. Arriba: en la Pila de llamadas subo al marco `ejecutar` (entrenar.py:51), donde se llama a `preparar_matriz`. Abajo: punto de parada al final de `preparar_matriz`; el `dropna()` ha quitado 386 filas con nulos a `X` pero no a `y`, y sus índices ya no coinciden (`False`).*

### 4.2 Depurador avanzado

Las respuestas las comprobé también con un script que emula los breakpoints con `sys.settrace` (evalúa cada condición en la misma línea que VS Code), para estar seguro de los valores.

| Ejercicio | Técnica usada | Condición o configuración | Qué observé (respuestas) | Captura |
|---|---|---|---|---|
| 1 · iteración | Expression / Hit Count | `i == 50` · Hit Count `== 51` | En la primera parada: `i=0`, lectura id 0 (P01, humedad 14.0), `deficit=8.0`, `acumulado=0.0`. Con `i == 50`: `acumulado = 818.75`, lectura `{'id': 50, 'parcela_id': 'P03', 'humedad_pct': 19.0, 'ph': 7.2}`. Primera `i` con `acumulado > 1000`: **61** (`acumulado = 1006.25`) | C4, C5 |
| 1 · paso a paso | Step Into/Out | — | Con F10 la ejecución pasa a la línea siguiente de `litros_acumulados` sin entrar. Marcos en `_redondear`: **6** (`_redondear`, `calcular_deficit`, `litros_acumulados`, `ejercicio_1`, `main`, `<module>`). Set Value `acumulado = 0` en `i == 50`: total final **1068.75** en lugar de 1887.5 | C4 |
| 2 · valor en dict/lista | Expression | `lectura["parcela_id"] == "P03" and lectura["humedad_pct"] < 16` | Primera lectura de P03 con humedad < 16: **id 56** (15.5). `resumen["P01"] is resumen["P02"]` → `True` (mismo `id`). Error: todas las parcelas comparten el mismo diccionario `plantilla` | C6 |
| 3 · longitud/estado | Expression / Hit Count | `i == 0 and len(ventana_actual) > 0` | Para en la **segunda** llamada con `ventana_actual = [16.0, 23.5, 31.0, 15.5, 23.0]`, que es también `agrupar_en_ventanas.__defaults__[1]`. Hit Count para la 2.ª llamada: **`== 26`**. Error: lista mutable como valor por defecto | C7 |
| 4 · excepciones | Raised Exceptions · Logpoint | Logpoint `Procesando fila {fila["id"]} · humedad={fila["humedad_pct"]}` | Falla en `a_float` (`return float(texto)`) con `ValueError: could not convert string to float: 'N/D'`; en el marco `convertir_lecturas`, `i = 37`. Ids de las filas rotas: **37, 63 y 88** (`'N/D'`, `''`, `'N/D'`) | C8 |

**Detalles del ejercicio 1.** Entre paradas con F5, `i` aumenta en 1 y `acumulado` crece en `deficit · 12,5`. El Hit Count es 51 y no 50 porque cuenta **visitas** a la línea empezando en 1, mientras que `i` empieza en 0: la visita 51 es `i == 50`. Al poner `acumulado = 0` en la iteración 50 se pierden los 818,75 litros acumulados hasta ese momento; el resto de lecturas se sigue sumando, por eso el total baja exactamente esa cantidad (1887,5 - 818,75 = 1068,75).

**Detalles del ejercicio 2.** Con la condición `parcela not in resumen` **en la línea `datos = resumen[parcela]` no se detiene nunca**, porque en esa línea la parcela ya se acaba de añadir. Hay que ponerla en la línea del `if`: entonces se detiene 6 veces, en las lecturas 0 a 5 (P01 a P06). La comparación `is` solo puede hacerse cuando ya existen P01 y P02, es decir, a partir de la tercera parada en el `if`. Con `len(datos["alertas"]) >= 3` en la línea `datos = resumen[parcela]`, la primera visita da `NameError` (todavía no existe `datos`) y VS Code se detiene para avisar; la primera parada real es en la lectura **id 24 de P01**, con la lista `[0, 10, 23]`. No es normal: P01 solo tiene una alerta (id 0); las ids 10 y 23 son de P05 y P06. Es la prueba de que las seis parcelas escriben en la misma lista.

**Correcciones** (cada una en su commit): diccionario nuevo por parcela (`8ca0e85`), `ventana_actual=None` y crear la lista dentro de la función (`441802d`), y `try/except ValueError` que anota la id en `rechazadas` y sigue (`b2bb194`). Las cuatro autocomprobaciones muestran [OK] (figura C9).

**Reflexión.**

- Uso un **punto de parada condicional** cuando el fallo depende de un dato concreto (una parcela, un valor raro): me ahorro pulsar F5 cientos de veces. Un **Hit Count** cuando sé *cuántas veces* se ejecuta antes de fallar, aunque no sepa el valor de las variables (como la 26.ª visita del ejercicio 3). Un **logpoint** cuando quiero ver la evolución sin parar el programa y sin tocar el código: a diferencia de un `print`, no hay que editar, guardar ni acordarse de borrarlo, y no acaba en un commit.
- Para un fallo en la iteración 7342 de 10 000: condición `i == 7341` (o Hit Count `== 7342`), o mejor *Raised Exceptions* si el fallo es una excepción, para parar justo en ella.
- `"justMyCode": false` interesa cuando sospecho que el problema está en cómo llamo a una librería y quiero entrar en el código de `pandas` o `sklearn`; el inconveniente es que Step Into se mete en cientos de líneas internas y es fácil perderse.
- **Errores de los ejercicios 2 y 3:** en los dos, varias partes del programa comparten **el mismo objeto mutable** sin darse cuenta. En el 2 se asigna el mismo diccionario a todas las claves (asignar no copia, solo crea otra referencia); en el 3 la lista por defecto se crea **una sola vez**, al definir la función, y sobrevive entre llamadas. En ambos casos `is` o `id()` en la consola lo demuestran.

![C4](capturas/C4_pila_redondear.png)

*Figura C4 · Punto de parada dentro de `_redondear`: la Pila de llamadas tiene 6 marcos (`_redondear`, `calcular_deficit`, `litros_acumulados`, `ejercicio_1`, `main`, `<module>`) y `valor = 8.0`.*

![C5](capturas/C5_condicion_i50.png)

*Figura C5 · Punto de parada condicional `i == 50`: `acumulado = 818.75` y la lectura `{'id': 50, 'parcela_id': 'P03', 'humedad_pct': 19.0, 'ph': 7.2}`.*

![C6](capturas/C6_valor_diccionario.png)

*Figura C6 · Condición `lectura["parcela_id"] == "P03" and lectura["humedad_pct"] < 16`: para en la lectura id 56. En la consola, `resumen["P01"] is resumen["P02"]` da `True` y P01 tiene las alertas `[0, 10, 23, 46]`, que en realidad son de varias parcelas.*

![C7](capturas/C7_longitud_estado.png)

*Figura C7 · Condición `i == 0 and len(ventana_actual) > 0`: para en la segunda llamada con `ventana_actual = [16.0, 23.5, 31.0, 15.5, 23.0]`, que es el mismo objeto que `agrupar_en_ventanas.__defaults__[1]` (`True`).*

![C8](capturas/C8_excepcion_logpoint.png)

*Figura C8 · Con «Raised Exceptions» marcado y el logpoint en la línea 109, la consola muestra «Procesando fila …» de la 0 a la 37 sin parar el programa. Arriba: para en `a_float` con `ValueError: could not convert string to float: 'N/D'`. Abajo: en el marco `convertir_lecturas`, `i = 37`.*

![C9](capturas/C9_ejercicios_antes_despues.png)

*Figura C9 · Los cuatro ejercicios antes y después de corregir.*

## 5. Parte D · Imágenes con Pillow

He implementado `redimensionar` (valida que el ancho y el alto sean positivos y devuelve `imagen.resize`, que crea una imagen nueva), `rasgos_imagen` (convierte a RGB, pasa a un array de NumPy y calcula la media de cada canal y el brillo con las medias) y `crear_mosaico` (lienzo blanco de `columnas·ancho × filas·alto`, con `filas` redondeado hacia arriba, y pega cada celda en `(posición % columnas, posición // columnas)`). Un commit por función.

![D1](capturas/D1_mosaico.png)

*Figura D1 · Mosaico de las 16 primeras muestras: los marrones más oscuros son los suelos más húmedos o con más materia orgánica.*

![D2](capturas/D2_rasgos_csv.png)

*Figura D2 · `rasgos.csv` y resumen de los rasgos de las 48 imágenes.*

![D3](capturas/D3_pruebas_imagenes.png)

*Figura D3 · Las pruebas de imágenes (estándar, propiedades, snapshot y excepciones) en verde.*

| Pregunta | Mi respuesta |
|---|---|
| Correlación de `brillo` con `humedad_pct` y con `materia_organica_pct`; ¿por qué ese signo? | -0,48 con la humedad y -0,74 con la materia orgánica. Es **negativa** porque el generador oscurece el marrón cuanto más húmedo y más rico en materia orgánica es el suelo (`oscuridad = 0,55·humedad/45 + 0,45·MO/3,5`), igual que en la realidad. Es más fuerte con la materia orgánica porque, en proporción a su rango, su peso en la fórmula es mayor. |
| PNG frente a JPG: tamaño medio en disco y diferencia de brillo | PNG 9,42 KB, JPG 1,25 KB (unas 7,5 veces menos). El brillo medio casi no cambia (77,352 frente a 77,346); por imagen la diferencia media es 0,036 y la máxima 0,12. Con JPG se gana espacio y se pierde información (es con pérdida: altera los píxeles, sobre todo el ruido de grano). Usaría PNG para etiquetas, máscaras o datos que no deben alterarse, y JPG para grandes colecciones de fotos donde el tamaño importa más que el detalle fino. |
| ¿Por qué `with Image.open` y `.convert`? | `Image.open` es perezoso: deja el fichero abierto y no lee los píxeles hasta que se necesitan. Sin `with`, los ficheros quedarían abiertos (en Windows no podría borrarlos o moverlos, y con miles de imágenes se agotan los descriptores). `.convert("RGB")` dentro del `with` obliga a leer los píxeles antes de cerrar y además unifica el modo: una imagen en escala de grises (`L`), con transparencia (`RGBA`) o con paleta (`P`) daría arrays de forma distinta. |
| ¿Por qué un tamaño común y qué le pasa a la proporción? | Un modelo recibe tensores de forma fija (por ejemplo 64×64×3): todas las imágenes deben tener el mismo número de píxeles para apilarlas en un lote. Si se fuerza a 64×64 una imagen que no es cuadrada, se **deforma** (se estira o se aplasta). Para conservar la proporción se recorta el centro o se rellenan los bordes antes de redimensionar. |

![D4](capturas/D4_analisis_brillo_png_jpg.png)

*Figura D4 · Cálculo de las correlaciones y comparación PNG/JPG. Repetí el análisis después de corregir el filtro de rangos de la Parte E, para que las imágenes salieran de datos limpios.*

No he hecho la ampliación de usar el brillo como variable del modelo: como las imágenes se generan **a partir de** la humedad y la materia orgánica, el brillo no aportaría información nueva.

## 6. Parte E · Pruebas

### 6.1 Plan de pruebas (diseñado antes de programarlo)

Elegí tres funciones con lógica de validación clara. Cada fila es un escenario BDD de mis tres funcionalidades (`practica_media`, `practica_redimensionar`, `practica_filtrar_parcela`) y además tiene su prueba unitaria equivalente.

| Función | Tipo de caso | Entrada | Resultado esperado | Prueba / escenario BDD | Resultado |
|---|---|---|---|---|---|
| `media` | Normal | `[7, 8, 9]` | `8.0` | BDD-1 «Media de una lista de valores típicos» · `test_media_normal` | OK |
| `media` | Límite | `[10]` · `[-5, 5]` · `[-3, -6]` | `10` · `0` · `-4.5` | BDD-1 «Casos límite de la media» (esquema) · `test_media_parametrizada` | OK |
| `media` | Límite | `[0.1, 0.2]` | `0.15` (con tolerancia) | BDD-1 «Casos límite de la media» | OK |
| `media` | Error | `[]` | `ValueError` que menciona «vacía» | BDD-1 «Una lista vacía se rechaza con un error» · `test_media_lista_vacia_lanza_valueerror` | FALLA al principio (`ZeroDivisionError`) → OK tras corregir |
| `redimensionar` | Normal | foto 32×32 → `(64, 64)`, `(100, 20)` | `.size` igual al pedido y la original sigue 32×32 | BDD-2 «La copia tiene el tamaño pedido» · PAR-2 | OK |
| `redimensionar` | Límite | `(1, 1)` | `.size == (1, 1)` | BDD-2 (esquema) · PRO (hypothesis 1-64) | OK |
| `redimensionar` | Error | `(0, 5)` · `(5, 0)` · `(-3, 4)` | `ValueError` («positivos») | BDD-2 «Un tamaño no positivo se rechaza» · `test_redimensionar_tamano_no_positivo_lanza_valueerror` | OK |
| `filtrar_por_parcela` | Normal | CSV con 3 lecturas de P01, 2 de P02 y 1 de P03; `"P02"` | 2 filas, todas de P02 | BDD-3 «Se obtienen solo las lecturas de una parcela existente» · EST-1 | OK |
| `filtrar_por_parcela` | Límite | `"P03"` (una sola fila) · `"p01"` (minúsculas) | 1 fila · 0 filas | BDD-3 «Número de lecturas de cada parcela» (esquema) | OK |
| `filtrar_por_parcela` | Error | `"P99"` (no existe) | DataFrame **vacío** con las mismas columnas, sin excepción | BDD-3 «Una parcela inexistente devuelve un resultado vacío» · EST-2 | OK |

### 6.2 Diagnóstico de las pruebas fallidas

La primera ejecución de `python -m pytest -v` dio **9 fallos, 40 superadas y 3 saltadas**.

| Prueba | Esperado | Obtenido | **Causa raíz** | Corrección (¿código o prueba?) |
|---|---|---|---|---|
| `test_filtrar_elimina_humedad_fuera_de_rango` | `[20.0, 30.0]` | `[20.0, -1.0, 105.0, 30.0]` | **1.** En `filtrar_valores_imposibles` la máscara era `(x < min) & (x > max)`: ningún número es a la vez menor que 0 y mayor que 100, así que nunca se elimina nada | Código: `\|` («o») · `c6b8a03` |
| `test_filtrar_humedad_en_los_limites[justo_bajo_cero]` y `[justo_sobre_100]` | se elimina | se conserva | Causa 1 | Código |
| BDD `test_se_eliminan_las_humedades_imposibles` · `test_los_valores_nulos_se_conservan` | quedan 2 | quedan 4 | Causa 1 | Código |
| BDD `test_fronteras_del_rango_de_humedad[-0.01-0]` y `[100.01-0]` | quedan 0 | queda 1 | Causa 1 | Código |
| `test_media_lista_vacia_lanza_valueerror` | `ValueError` («vacía») | `ZeroDivisionError` | **2.** `media` dividía entre `len(valores)` sin comprobar la lista vacía (y por la misma razón `error_medio_por_parcela` fallaría con una parcela sin predicciones en vez de dar `NaN`) | Código: `ValueError` explícito y `NaN` en parcelas vacías · `2e7ea2d` |
| `test_dividir_no_fuga_de_datos` | media del entrenamiento escalado = 0 | medias distintas de 0 (hasta 0,016 con los 2000 registros) | **3.** `dividir_y_escalar` ajustaba el `StandardScaler` con **todo** `X` antes de partir: el escalador «veía» el conjunto de prueba (fuga de datos) | Código: partir primero y ajustar solo con el entrenamiento; validar `test_size` · `d48cdc5` |

Había **3 causas raíz para 9 pruebas fallidas** (7 + 1 + 1). Corregir una causa arregla varias pruebas a la vez porque esas pruebas no prueban cosas distintas: comprueban **el mismo código** desde ángulos diferentes (una prueba estándar, dos parametrizadas y cuatro escenarios BDD pasan todos por la misma línea de `filtrar_valores_imposibles`). Por eso conviene agrupar los fallos por causa antes de tocar nada: si hubiera ido prueba por prueba, habría «arreglado» siete veces lo mismo, o peor, habría cambiado las expectativas de las pruebas. Ninguna corrección ha tocado una prueba: en los tres casos el error estaba en el código (el Apéndice A del enunciado lo confirma).

![E1](capturas/E1_pytest_con_fallos.png)

*Figura E1 · Primera ejecución: los 9 fallos y sus mensajes esperado/obtenido.*

### 6.3 Tipos de prueba realizados

He hecho **todas** las prácticas del catálogo (más que los mínimos), con un commit por fichero o tipo.

| Tipo | Herramienta | Pruebas que he escrito (ids) | Qué aporta / cuándo lo usaría | Dificultad |
|---|---|---|---|---|
| Estándar | pytest | EST-1 … EST-16 | Lo básico: un caso concreto con su resultado. Para fijar el comportamiento normal de cada función | Baja; en EST-11 descubrí que el bosque con `n_jobs=-1` no da predicciones idénticas bit a bit (ver abajo) |
| Parametrizada | parametrize | PAR-1 … PAR-4 | Muchos casos con un solo test, cada uno con nombre propio en el informe. Ideal para valores límite | Baja |
| Con mocks | unittest.mock | MOC-1 … MOC-4 | Aísla de dependencias lentas o con efectos (disco, base de datos, gráficos) y comprueba **cómo** se usan | Media: hay que acertar con el sitio del `patch` |
| De excepciones | pytest.raises | EXC-1 … EXC-6 + regresión de v0.1.1 + huecos de cobertura | Asegura que los errores se rechazan de forma controlada, con el tipo y el mensaje correctos | Baja |
| Por propiedades | hypothesis | PRO-1 … PRO-4 | Comprueba reglas generales con cientos de entradas generadas, incluidas las raras | Media: pensar una propiedad útil cuesta más que pensar un ejemplo |
| Snapshot | syrupy | SNA-1, SNA-2 | Compara resultados grandes con una «foto» revisada; detecta cambios no intencionados | Media: el `NaN` no es igual a sí mismo y hay que serializarlo |
| Doctests | doctest | DOC-1 … DOC-4 (+ `evaluar`) | La documentación se ejecuta y no puede quedar desactualizada | Baja; la salida debe ser exacta |
| Integración | fixtures | INT-1, INT-2 | Prueba que las piezas reales funcionan juntas (CSV → limpieza → modelo → ficheros) | Media |
| Integración con BD real | Testcontainers | TC-1, TC-2 | El mismo código contra SQLite y PostgreSQL real | Media; sin Docker en mi equipo |
| Casos de prueba | pytest-bdd | BDD-1, BDD-2, BDD-3 | El plan de pruebas en lenguaje natural, ejecutable y entendible por alguien que no programa | Media: el texto debe coincidir exactamente |
| Funcional / E2E | Playwright | E2E-1 … E2E-4 | Prueba el sistema completo como un usuario, en un navegador real | Media; lento comparado con el resto |

**Hallazgo en EST-11 (misma semilla, mismas predicciones):** con `assert_array_equal` falló porque entre el 43 % y el 53 % de las predicciones (según la ejecución) difieren en unos 4e-14. El bosque usa `n_jobs=-1` y suma las predicciones de los árboles en paralelo; el orden de la suma cambia y la suma en coma flotante no es asociativa. El modelo sí es reproducible; la prueba debe compararlo con tolerancia (`assert_allclose(rtol=1e-12)`).

**Mocks: «se parchea donde se usa, no donde se define».** `entrenar.py` hace `from .grafico import ...`: al importar, copia la referencia a la función en su propio espacio de nombres `calidad_suelo.entrenar`. Si parcheo `calidad_suelo.visualizacion.grafico_importancias`, cambio el nombre en el módulo original, pero `entrenar` sigue teniendo su copia de la referencia a la función real, y el mock no se entera. Por eso en MOC-1 parcheo `calidad_suelo.entrenar.grafico_importancias`. En MOC-2 es distinto: `regresor.py` hace `import joblib` y llama a `joblib.dump`, así que busca el atributo en el módulo `joblib` en cada llamada y basta con parchear `calidad_suelo.modelos.regresor.joblib.dump`. En MOC-4 usé `wraps=` para «espiar» `generar_imagen_muestra`: cuenta las llamadas (4, una por fila) pero deja que se ejecute la función real.

**Propiedades:** escribí que `evaluar(y, y)` da siempre error 0, que filtrar es **idempotente** (filtrar dos veces = filtrar una), que `categoria` es **monótona** (si el índice sube, la categoría nunca baja) y que el filtrado nunca devuelve más filas de las que recibe, mezclando `NaN`. Hypothesis puede encontrar casos que a mí no se me ocurrirían: valores enormes como `1e6` (donde el MAE de una lista consigo misma podría no ser exactamente 0 por redondeo), listas de un solo elemento, `-0.0`, o justo los límites `0` y `100`. Si encuentra un fallo, lo reduce al ejemplo mínimo.

**Snapshot:** no se debe hacer snapshot de datos aleatorios (ni de fechas actuales o rutas absolutas) porque la «foto» cambiaría en cada ejecución: la prueba fallaría siempre sin que haya un error, o acabaríamos actualizándola sin mirar, que es lo mismo que no tenerla. Mis dos snapshots usan datos deterministas: listas escritas a mano y un mosaico de colores sólidos. Revisé el fichero `.ambr` generado antes del commit.

**Testcontainers:** una base de datos real aporta lo que SQLite no tiene: **tipos estrictos** (SQLite acepta casi cualquier valor en cualquier columna), el **dialecto SQL** real de producción (funciones, comillas, mayúsculas), **concurrencia** y el comportamiento real del controlador (`psycopg2`). En mi equipo **no hay Docker**, así que las 5 variantes PostgreSQL se **saltan solas** (`SKIPPED: Docker no está disponible`) y las 5 de SQLite pasan. He comprobado que las librerías opcionales (`testcontainers`, `psycopg2-binary`) sí están instaladas: el salto se debe solo a Docker. Para TC-2 tuve que crear una fixture propia de módulo (`bd_cargada`), porque la fixture parametrizada del ejemplo usa `tmp_path`, que es de función, y una fixture de módulo no puede depender de una de función; la mía usa `tmp_path_factory`.

### 6.4 BDD

Escribí las tres funcionalidades (la ampliación opcional). La principal es BDD-1:

```gherkin
# language: es
Característica: Media aritmética de las lecturas de un sensor
  Para resumir muchas lecturas de un sensor con un único número
  Como analista de datos de la cooperativa
  Quiero calcular su media y que una lista vacía se rechace con un error claro

  # Plan de pruebas (informe 6.1) · media · caso NORMAL
  Escenario: Media de una lista de valores típicos
    Dado la lista de valores 7, 8, 9
    Cuando calculo la media
    Entonces el resultado es 8

  # Plan de pruebas (informe 6.1) · media · casos LÍMITE
  Esquema del escenario: Casos límite de la media
    Dado la lista de valores <valores>
    Cuando calculo la media
    Entonces el resultado es <media>

    Ejemplos:
      | valores  | media |
      | 10       | 10    |
      | 1, 2     | 1.5   |
      | 0.1, 0.2 | 0.15  |
      | -5, 5    | 0     |
      | -3, -6   | -4.5  |

  # Plan de pruebas (informe 6.1) · media · caso de ERROR
  Escenario: Una lista vacía se rechaza con un error
    Dado una lista vacía
    Cuando calculo la media
    Entonces se produce un ValueError que menciona «vacía»
```

**Cómo se enlaza con el plan:** cada bloque lleva un comentario con su fila del plan (6.1). El caso normal es un `Escenario`, los límites son un `Esquema del escenario` con su tabla de `Ejemplos` y el error es un `Escenario` cuyo `Entonces` comprueba la excepción. En el `.py`, el paso `Cuando calculo la media` captura el `ValueError` en el contexto en lugar de dejarlo escapar, para que el `Entonces` pueda comprobarlo. El resultado se compara con `pytest.approx` porque `0.1 + 0.2` no es exacto en coma flotante. BDD-2 (`redimensionar`) y BDD-3 (`filtrar_por_parcela`) siguen el mismo esquema y cubren el resto del plan.

![E5](capturas/E5_bdd.png)

*Figura E5 · `pytest tests/bdd -v`: los 29 escenarios (11 de los ejemplos y 18 míos) en verde.*

### 6.5 Resultados e informes

| Métrica | Valor |
|---|---|
| Pruebas ejecutadas / superadas / fallidas / saltadas | 140 / 135 / 0 / 5 (más 6 E2E superadas, que se ejecutan aparte con `-m e2e`) |
| Cobertura total (líneas · ramas) | 88,9 % · 87,2 % (total combinado 89 %) |
| Tiempo total | 11,9 s (E2E: 5,6 s) |

**Resumen generado por `scripts/resumen_informes.py`:** ver el Anexo, donde está completo.

![E2](capturas/E2_todo_en_verde.png)

*Figura E2 · Batería completa en verde con todos los informes generados.*

![E3](capturas/E3_pytest_html.png)

*Figura E3 · `informes/pytest.html` en el navegador: 135 superadas, 5 saltadas con su motivo.*

Nota: si se abre `pytest.html` con doble clic desde una carpeta cuya ruta tiene «ñ» (como `pr03-viñedos`), la tabla sale **vacía**. El JavaScript de pytest-html codifica dos veces la URL y `history.pushState` falla. Se ve bien si se sirve por HTTP (`python -m http.server -d informes`) o desde una ruta sin caracteres especiales.

![E8](capturas/E8_cobertura_terminal.png)

*Figura E8 · Cobertura en la terminal con la columna `Missing`.*

![E8b](capturas/E8b_cobertura_html.png)

*Figura E8b · Informe HTML de cobertura por módulo.*

![E8c](capturas/E8c_cobertura_imagenes_lineas_rojas.png)

*Figura E8c · Un módulo con líneas sin cubrir (en rojo): el `main()` de `imagenes.py`.*

![E6](capturas/E6_integracion.png)

*Figura E6 · `tests/integracion`: PASSED con SQLite y SKIPPED con PostgreSQL («Docker no está disponible»).*

![E7](capturas/E7_e2e_ejecucion.png)

*Figura E7 · Las 6 pruebas E2E con Playwright (Chromium), con traza, vídeo y capturas en `informes/playwright/`.*

![E7c](capturas/E7c_playwright_calidad_baja.png)

*Figura E7c · Captura final que guardó Playwright en E2E-1: un suelo malo da «Calidad baja».*

![E7b](capturas/E7b_traza_playwright.png)

*Figura E7b · Traza de E2E-1 abierta con `playwright show-trace`: a la izquierda las 15 acciones de la prueba (rellenar, elegir, pulsar y las dos comprobaciones) y en el centro la página tal como estaba en la última comprobación, con «Calidad baja» y sin mensaje de error.*

![E4](capturas/E4_doctests.png)

*Figura E4 · Doctests (`--doctest-modules`): los 7 pasan.*

**Líneas sin cubrir y por qué.** La primera vez el informe de cobertura me enseñó un hueco real: los dos `ValueError` de `crear_mosaico` y los errores de `importancias()` no los probaba nadie. Añadí esas pruebas (`926cc66`) y la cobertura pasó del 87 % al 89 %. Lo que queda sin cubrir es, sobre todo, los `main()` de línea de comandos (`generador`, `entrenar`, `imagenes`, `web`), que he ejecutado a mano muchas veces durante la práctica pero no tienen prueba automática. Además: en `web.py`, las rutas `/` y `/predecir` con éxito solo las recorren las pruebas E2E, que se ejecutan aparte y sin medir cobertura, y el error de «variedad u orientación no válidas»; en `metricas.py`, el `ValueError` de longitudes distintas en `evaluar`; en `imagenes.py`, `imagen_a_array`; y en `generador.py`, el formato no válido de `guardar_dataset`. Son buenos candidatos para la siguiente ronda de pruebas.

### 6.6 Prueba de mutación manual

| Error intencionado (archivo y cambio) | Pruebas que lo detectaron (y tipo) | Cómo lo revertí |
|---|---|---|
| `preprocesado.py`: `(df[columna] < minimo)` → `(df[columna] <= minimo)` (elimina también el valor justo en el límite) | 2: `test_filtrar_humedad_en_los_limites[limite_inferior]` (**parametrizada** de valores límite) y el escenario BDD `Fronteras del rango de humedad [0-1]` (**BDD, esquema**). Ninguna prueba con valores «normales» lo detecta | `git restore calidad_suelo/preprocesado.py` |
| `metricas.py`: `sum(valores) / len(valores)` → `sum(valores) / (len(valores) + 1)` | 15: doctests de `media` y `error_medio_por_parcela`, **estándar** (`test_media_normal`, EST-9, EST-10), **parametrizadas**, **BDD** (5 escenarios), **propiedades** (la media entre el mínimo y el máximo) y **snapshot** (SNA-1) | `git restore calidad_suelo/metricas.py` |

La primera mutación demuestra que los casos límite son imprescindibles: un error de `<` por `<=` solo cambia el comportamiento justo en la frontera. En la segunda, curiosamente, el caso `[-5, 5] → 0` **sigue pasando** con la mutación (0 / 3 = 0): un caso de prueba que da 0 es débil para detectar errores en una división. Después de revertir, todo vuelve a estar en verde (126 superadas en ese momento).

![E9](capturas/E9_mutacion.png)

*Figura E9 · Las dos mutaciones, las pruebas que fallan en cada una y la ejecución tras `git restore`.*

### 6.7 Mismas pruebas, dos entornos

| | venv + pip | uv |
|---|---|---|
| Pruebas superadas | 126 superadas · 5 saltadas (6 E2E deseleccionadas) | 126 superadas · 6 saltadas |
| pandas / scikit-learn | 3.1.2 / 1.10.0 | 3.1.2 / 1.10.0 |

(Medido en v0.1.0, con 126 pruebas.) Los resultados son los mismos. Las diferencias que hay se explican así:

- **Python 3.12 frente a 3.14:** `uv` elige el Python más nuevo que encuentra si `requires-python = ">=3.10"` lo permite. No ha cambiado nada, pero podría hacerlo.
- **Una prueba saltada más en uv:** el módulo E2E se salta entero con `importorskip("playwright")` porque el grupo `e2e` no se instala con `uv sync` por defecto; en el `venv` sí estaba instalado y las 6 E2E aparecen como deseleccionadas (`-m 'not e2e'`).
- **Por qué podrían aparecer diferencias:** con otras versiones de pandas o scikit-learn pueden cambiar los avisos, los redondeos o el orden de los resultados (por ejemplo el del bosque aleatorio). `uv.lock` es universal y elige versiones distintas según el Python (para 3.10 bajaría scikit-learn a 1.7.2), así que dos personas con el mismo lock pero distinto Python no tienen exactamente lo mismo. Se evita fijando la versión de Python (`uv python pin 3.12`).

![E10](capturas/E10_venv_vs_uv.png)

*Figura E10 · Ejecución en los dos entornos y versiones de las librerías.*

## 7. Parte F · Documentación

- Docstrings completados (estilo Google: resumen, Args, Returns, Raises): `RepositorioLecturas.filtrar_por_parcela`, `metricas.evaluar` (con un doctest), `RegresorCalidadSuelo.importancias` y `preprocesado.preparar_matriz`. Al añadir `RepositorioLecturas.parcelas()` en la v0.2.0 también le escribí su docstring. Salida de `comprobar_docstrings.py`: «Faltan 4 docstring(s)» → «Todos los elementos públicos tienen docstring.»
- He completado el README como **guía de desarrollador**: problema, entorno con `venv + pip` y con `uv`, diagrama de clases en Mermaid, tabla de módulos, API pública, cuatro ejemplos (ejecutados antes de escribirlos, con su salida real), un comando por tipo de prueba con el resultado de la última ejecución, e instalación y versiones.
- **¿A quién va dirigida?** A quien va a **programar, mantener o ampliar** el componente: otra persona del equipo de datos. Por eso explica la arquitectura, la API y cómo probar. A un **manual de usuario** le faltaría cómo usar la aplicación web paso a paso, con capturas, qué significa cada categoría de calidad y preguntas frecuentes, sin hablar de código. A una **guía de administrador** le faltarían los requisitos del servidor, cómo desplegar la web en producción (no con el servidor de desarrollo de Flask), la configuración de la base de datos, copias de seguridad del modelo y los datos, registros y resolución de incidencias.

![F1](capturas/F1_docstrings.png)

*Figura F1 · `comprobar_docstrings.py` antes y después.*

![F2](capturas/F2_readme_github.png)

*Figura F2 · README renderizado en GitHub.*

![F2b](capturas/F2b_readme_mermaid_github.png)

*Figura F2b · GitHub dibuja el diagrama de clases Mermaid del README sin necesidad de ninguna herramienta.*

## 8. Parte G · Empaquetado y distribución

He rellenado los metadatos (`authors`, URL del repositorio y del CHANGELOG en `[project.urls]`, titular de `LICENSE`), he construido con `python -m build`, validado con `twine check` (PASSED) e instalado el wheel en un entorno limpio, ejecutando desde `%TEMP%`.

![G1](capturas/G1_build_twine.png)

*Figura G1 · `python -m build` y `twine check` con PASSED para el wheel y el sdist.*

![G2](capturas/G2_contenido_wheel.png)

*Figura G2 · Contenido del wheel: solo el paquete `calidad_suelo` y los metadatos.*

![G3](capturas/G3_instalacion_limpia.png)

*Figura G3 · Instalación limpia: `__file__` está en `site-packages` y el comando `calidad-suelo-entrenar` funciona.*

| Pregunta | Respuesta |
|---|---|
| ¿Qué hay (y qué no) dentro del wheel? ¿Por qué? | Solo el código del paquete `calidad_suelo/` (con sus subpaquetes `datos` y `modelos`) y la carpeta `dist-info` con `METADATA` (que incluye el README), `LICENSE`, `entry_points.txt` (los dos comandos) y `RECORD`. **No** están `tests/`, `scripts/`, `ejercicios/`, `guias/`, `datos/` ni `informes/`, porque `[tool.setuptools.packages.find]` solo incluye `calidad_suelo*`: quien instala el componente necesita usarlo, no desarrollarlo. La licencia viaja por `license-files = ["LICENSE"]`. |
| Wheel frente a sdist | El **wheel** es un paquete ya construido: `pip` solo lo descomprime en `site-packages`, sin ejecutar nada; es rápido y lo prefiero siempre que exista. El **sdist** (`.tar.gz`) es el código fuente: `pip` tiene que construirlo en el destino con el backend (setuptools). Sirve de respaldo para plataformas sin wheel o para quien quiera auditar o modificar el código. Como mi paquete es Python puro, el wheel `py3-none-any` vale para cualquier sistema. |
| ¿Por qué hay que probar la instalación desde otro directorio? | Porque desde la raíz del proyecto `import calidad_suelo` encuentra la carpeta del código fuente (el directorio actual va primero en `sys.path`) y parece que funciona aunque el wheel esté mal construido (por ejemplo, si le faltara un subpaquete). Desde `%TEMP%` solo puede importarse lo instalado; lo confirma que `__file__` contiene `site-packages`. |

**Clasificación SemVer** (partiendo de `1.2.3`):

| N.º | Cambio | Versión | Justificación |
|---:|---|---|---|
| 1 | Errata en el mensaje de `media` | 1.2.4 | Corrige un defecto sin añadir nada: PARCHE. (Si alguien comparase el texto exacto del mensaje se rompería, pero los mensajes no forman parte del contrato; el tipo de excepción sí.) |
| 2 | Nuevo método `parcelas()` | 1.3.0 | Funcionalidad nueva y compatible: lo que ya funcionaba sigue funcionando. MENOR. |
| 3 | `evaluar` → `evaluar_modelo` sin alias | 2.0.0 | Incompatible: el código que llama a `evaluar` deja de funcionar. MAYOR. |
| 4 | Parámetro opcional `semilla` en `guardar_muestras` | 1.3.0 | Añade funcionalidad; al ser opcional (con el valor por defecto que reproduce el comportamiento actual) las llamadas existentes siguen igual. MENOR. |
| 5 | `NaN` → `None` en `error_medio_por_parcela` | 2.0.0 | Discutible. Parece un detalle, pero cambia el tipo devuelto: quien hace `math.isnan(v)` recibe un `TypeError` con `None`, y `entrenar.py` ya convierte `NaN` a `None` para el JSON. Mi política: si un cambio puede romper código correcto que sigue la documentación, es MAYOR. |
| 6 | Optimización sin cambio de resultados | 1.2.4 | Ni añade API ni cambia comportamiento observable: PARCHE. |
| 7 | Se elimina el soporte de Python 3.10 | 2.0.0 | Discutible. Para quien usa 3.10 es incompatible: `pip` ya no le instalará la versión nueva. Hay proyectos que lo tratan como MENOR porque `pip` simplemente se queda con la última versión compatible y nada se rompe en caliente. Mi política: MAYOR mientras sea un componente estable (≥ 1.0), avisándolo antes en el CHANGELOG. |
| 8 | Nuevo tipo de modelo `"gradiente"` | 1.3.0 | Amplía los valores aceptados sin cambiar los existentes. MENOR. |
| 9 | Validación del tamaño en `generar_imagen_muestra` | 1.2.4 | Corrige un defecto: antes devolvía basura en silencio o un error confuso. PARCHE (es la v0.1.1 de esta práctica). |
| 10 | `pandas>=2.3` sin cambios de API | 1.2.4 | Discutible. La API no cambia, pero quien tenga pandas 2.2 deberá actualizarlo al instalar. Si no hay cambios funcionales, PARCHE; si la subida es por usar algo nuevo de pandas, iría con el MENOR que lo use. Mi política: PARCHE, indicándolo en el CHANGELOG (sección «Cambiado»). |

**Versiones publicadas:**

| Versión | Cambio | PR | Etiqueta | Wheel |
|---|---|---|---|---|
| v0.1.0 | Primera versión funcional, probada y documentada | #1 a #5 | sí | `calidad_suelo-0.1.0-py3-none-any.whl` |
| v0.1.1 | PARCHE: `generar_imagen_muestra` lanza `ValueError` («positivos») si el tamaño no es positivo. Primero escribí la prueba de regresión (3 fallos, roja) y después el código | #7 (`release/v0.1.1`) | sí | `calidad_suelo-0.1.1-py3-none-any.whl` |
| v0.2.0 | MENOR: `RepositorioLecturas.parcelas()` (lista ordenada y sin repetidos; vacía si el fichero no tiene filas), con 3 pruebas escritas antes, docstring, README y CHANGELOG | #8 (`release/v0.2.0`) | sí | `calidad_suelo-0.2.0-py3-none-any.whl` |

Cada versión recorrió el ciclo completo: prueba nueva en rojo, código, batería completa como regresión (129 y 132 superadas), docstring, `CHANGELOG`, `__version__`, fusión de la rama y etiqueta anotada en `main`. Tras cada versión reconstruí el paquete y comprobé que el nombre del wheel sale de `__version__`.

![G4](capturas/G4_tags_y_changelog.png)

*Figura G4 · `git tag -l` con las tres etiquetas, el commit que marca cada una y el CHANGELOG.*

![G5](capturas/G5_instalacion_desde_etiqueta.png)

*Figura G5 · Instalación desde las etiquetas `@v0.1.1` y `@v0.2.0`: al cambiar de etiqueta, el componente se actualiza. Hecho con el repositorio local (`git+file://`).*

![G5b](capturas/G5b_instalacion_desde_github.png)

*Figura G5b · La misma instalación desde GitHub (`git+https://github.com/maarcosah/vinedo-calidad-suelo.git@v0.1.1` y después `@v0.2.0`), en un entorno limpio y ejecutando desde `%TEMP%`.*

![G6](capturas/G6_release_github.png)

*Figura G6 · Release v0.2.0 en GitHub con el wheel y el sdist adjuntos. También publiqué la Release v0.1.1 con los suyos.*

Un detalle que ilustra la inmutabilidad: al publicar cambié de cuenta de GitHub (de `maarcosah-fp`, la que había puesto en los metadatos, a `maarcosah`). Los paquetes de v0.1.1 y v0.2.0 ya estaban construidos desde sus etiquetas, así que su `METADATA` conserva la URL antigua. No los he reconstruido ni he movido las etiquetas: he corregido la URL en `main` (PR #11) y la llevará la próxima versión.

**Preguntas.**

- **¿Por qué una versión publicada es inmutable?** Porque otras personas dependen de que `0.1.1` signifique siempre lo mismo. Si la cambiara, dos instalaciones de «la misma versión» tendrían código distinto: un error no se podría reproducir, los ficheros lock y las sumas de comprobación dejarían de cuadrar y nadie podría fiarse del número. Si me equivoco, publico `0.1.2`. PyPI lo impone: no deja volver a subir un nombre y una versión, ni siquiera después de borrarlos.
- **¿Ventaja de instalar desde una etiqueta frente a `main`?** La etiqueta apunta siempre al mismo commit: la instalación es reproducible y sé exactamente qué versión tengo. `main` cambia con cada fusión, así que dos instalaciones en días distintos pueden dar código distinto, incluso a medio terminar.
- **¿Cómo evitar romper a quien dependa de mí al renombrar una función?** Con una **deprecación**: en una versión MENOR añado `evaluar_modelo` y dejo `evaluar` como alias que llama a la nueva y emite un `DeprecationWarning` («usa evaluar_modelo; evaluar se eliminará en 2.0.0»), y lo anoto en el CHANGELOG («Obsoleto»). Más adelante, en la siguiente MAYOR, elimino el alias y lo anoto en «Eliminado». Así hay tiempo para adaptarse.
- **¿Qué no debe incluir un paquete publicado?** Datos (ni de prueba ni reales), secretos (tokens, contraseñas, `.env`), entornos virtuales, cachés (`__pycache__`, `.pytest_cache`), resultados generados, modelos entrenados pesados que no hagan falta, ni ficheros personales. El `.gitignore` y `packages.find` lo controlan; lo verifiqué listando el wheel (figura G2).

## 9. Parte H · Git

```text
*   2a292da chore: fusiona docs/informe-final (PR #10, informe final)
|\
| * 9438690 chore(git): marca PDF e imágenes como binarios para que autocrlf no los altere
| * 2e7663a docs(informe): redacta el informe final y genera su PDF
| * ... (capturas, evidencias, .gitignore, README y pruebas que pidió la cobertura)
|/
*   72b4d25 chore: fusiona docs/cuaderno-colab (PR #9, prototipo en Colab)
|\
| * ecd7819 docs(cuaderno): añade el cuaderno del prototipo con los diez TODO resueltos y ejecutado
|/
*   dbcaf95 (tag: v0.2.0) chore: fusiona release/v0.2.0 (PR #8, versión 0.2.0)
|\
| * 3e2399e chore(release): publica la versión 0.2.0 con su entrada en el CHANGELOG
| * 2b94e3e docs(readme): documenta RepositorioLecturas.parcelas en la API y el diagrama
| * 81469fa feat(repositorio): añade RepositorioLecturas.parcelas con la lista ordenada de parcelas
| * 82449a8 test(repositorio): añade las pruebas de RepositorioLecturas.parcelas con su caso límite
|/
*   a0e73c1 (tag: v0.1.1) chore: fusiona release/v0.1.1 (PR #7, versión 0.1.1)
|\
| * 3ad7b60 chore(release): publica la versión 0.1.1 con su entrada en el CHANGELOG
| * ed9c563 fix(imagenes): valida que el tamaño sea positivo en generar_imagen_muestra
| * 0a87acd test(imagenes): añade la prueba de regresión del tamaño no positivo en generar_imagen_muestra
|/
*   0621a75 chore: fusiona chore/metadatos (PR #6, metadatos del paquete)
|\
| * 2c304a1 build(metadatos): rellena autor, URLs del repositorio y titular de la licencia
|/
*   d2d8567 (tag: v0.1.0) chore: fusiona docs/guia-desarrollador (PR #5, documentación)
|\
| * 71d1869 docs(readme): completa la guía de desarrollador con entorno, Mermaid, API, ejemplos y pruebas
| * af39e4b docs(preprocesado): añade el docstring de preparar_matriz
| * e528a9f docs(modelo): añade el docstring de importancias
| * 52124d9 docs(metricas): añade el docstring de evaluar con un doctest
| * 011a593 docs(repositorio): añade el docstring de filtrar_por_parcela
|/
*   9c431c8 chore: fusiona feature/pruebas (PR #4, pruebas)
|\
| * ab7c7ce test(informes): añade los informes JUnit, HTML, cobertura, BDD y Playwright
| * ... (17 commits de pruebas, uno por fichero o tipo, y 3 de correcciones por causa raíz)
| * c6b8a03 fix(preprocesado): usa «o» en la máscara de rangos para eliminar los valores imposibles
|/
*   31f7d22 chore: fusiona feature/imagenes (PR #3, imágenes con Pillow)
|\
| * 934ed2e · fea77a8 · 1c82010  (una función por commit)
|/
*   48c7e82 chore: fusiona fix/depuracion (PR #2, depuración)
|\
| * f56584f · b2bb194 · 441802d · 8ca0e85 · 810a10d · 3b68679 · 4672333 · 244649f  (un error por commit)
|/
*   6176bc3 chore: fusiona chore/entorno (PR #1, entornos aislados)
|\
| * 9b918c7 build(deps): añade seaborn a pyproject.toml con uv y guarda uv.lock
| * dc12c60 build(deps): añade seaborn a requirements.txt y guarda las versiones exactas
|/
* 894c3a6 chore: añade la plantilla inicial del componente calidad_suelo
```

(Salida resumida; la completa está en la figura H1.)

| Dato | Valor |
|---|---|
| Nº de commits | 62 commits de trabajo y 12 de fusión |
| Pull Requests fusionados | 10 (una rama por parte: `chore/entorno`, `fix/depuracion`, `feature/imagenes`, `feature/pruebas`, `docs/guia-desarrollador`, `chore/metadatos`, `release/v0.1.1`, `release/v0.2.0`, `docs/cuaderno-colab`, `docs/informe-final`), más el #11 (`docs/publicacion-github`), que apunta las URL a la cuenta definitiva y añade las capturas de GitHub, y el #12 (`docs/capturas-colab-vscode`), con las capturas de Colab y del depurador de VS Code |
| Etiquetas | v0.1.0 · v0.1.1 · v0.2.0 |

Los mensajes siguen *Conventional Commits* (`tipo(ámbito): descripción`) con la descripción en español y en imperativo, y cada commit hace una sola cosa: un error corregido, una función o un fichero de pruebas. Así el historial cuenta la práctica y cualquier cambio se puede revertir por separado.

![H1](capturas/H1_grafo_git.png)

*Figura H1 · `git log --oneline --graph --all --decorate`, tras fusionar el PR #10.*

![H2](capturas/H2_pull_requests.png)

*Figura H2 · Los Pull Requests de las partes, fusionados en GitHub (<https://github.com/maarcosah/vinedo-calidad-suelo/pulls?q=is%3Apr+is%3Aclosed>). Las fusiones las hice en local con `git merge --no-ff`; al publicar, subí cada rama y abrí su PR antes de subir `main`, y GitHub los marcó como fusionados al recibir los commits de fusión. Los #11 y #12 los fusioné ya desde GitHub.*

## 10. Conclusiones

- **Lo que más me ha costado de cada fase.**
  - *Entornos:* entender que «en Colab funciona» no significa que el proyecto declare lo que usa.
  - *Depuración:* el error engañoso, que obliga a dejar de mirar la línea del traceback y subir por la pila; y en los ejercicios, darme cuenta de que una condición puede no cumplirse nunca por la línea en la que está el breakpoint.
  - *Imágenes:* no confundir `(ancho, alto)` de Pillow con `(alto, ancho, canales)` de NumPy.
  - *Pruebas:* pensar propiedades en lugar de ejemplos, y acertar con el sitio del `patch`.
  - *Documentación:* que los ejemplos del README sean reales, es decir, ejecutarlos antes de escribirlos.
  - *Empaquetado:* clasificar los casos dudosos de SemVer y decidir una política.
  - *Git:* mantener commits pequeños y una rama por parte sin mezclar trabajo.
- **¿Qué tipo de prueba me ha parecido más útil y por qué? ¿Cuál menos?** Las **parametrizadas de valores límite**: en la mutación fueron las únicas que detectaron el cambio de `<` por `<=`, y son muy baratas de escribir. También me ha sorprendido la utilidad del **informe de cobertura**, que me señaló un hueco real. La que menos me ha aportado aquí ha sido el **snapshot**: con resultados pequeños, un `assert` explícito se lee mejor y la «foto» es fácil de actualizar sin pensar.
- **¿Qué haría diferente?** Escribiría el plan de pruebas y las pruebas de límites **antes** de tocar el código, porque los dos errores silenciosos (el filtro con `&` y la fuga de datos) dejaban el programa funcionando con resultados peores y solo una prueba podía delatarlos. También fijaría la versión de Python desde el principio (`uv python pin`) y declararía todas las dependencias directas, incluida `joblib`.
- **Para compartir en clase:** la mayor lección es que **«no falla» no es lo mismo que «es correcto»**: el pipeline terminaba sin errores con un R² de 0,806, pero filtraba mal y tenía fuga de datos. Solo las pruebas, y en concreto las de valores límite y la de «no fuga de datos», lo demostraron.

## Anexo · Informes de pruebas incorporados

Generados con el comando del apartado 6 de la guía de pruebas sobre la versión final y resumidos con `python scripts/resumen_informes.py`. Los originales (`junit.xml`, `pytest.html`, `cobertura.xml`, `cobertura_html/`, `bdd.json` y `playwright/`) están en la carpeta `informes/` del repositorio.

### Resultados de las pruebas (JUnit)

| Fichero | Superadas | Fallidas | Saltadas |
|---|---:|---:|---:|
| `tests/bdd/test_limpieza_lecturas.py` | 6 | 0 | 0 |
| `tests/bdd/test_practica_filtrar_parcela.py` | 5 | 0 | 0 |
| `tests/bdd/test_practica_media.py` | 7 | 0 | 0 |
| `tests/bdd/test_practica_redimensionar.py` | 6 | 0 | 0 |
| `tests/bdd/test_validacion_formulario.py` | 5 | 0 | 0 |
| `tests/integracion/test_bd_contenedor.py` | 5 | 0 | 5 |
| `tests/integracion/test_pipeline.py` | 6 | 0 | 0 |
| `tests/unitarios/test_excepciones.py` | 20 | 0 | 0 |
| `tests/unitarios/test_imagenes.py` | 7 | 0 | 0 |
| `tests/unitarios/test_metricas.py` | 5 | 0 | 0 |
| `tests/unitarios/test_mocks.py` | 6 | 0 | 0 |
| `tests/unitarios/test_modelo.py` | 3 | 0 | 0 |
| `tests/unitarios/test_parametrizado.py` | 23 | 0 | 0 |
| `tests/unitarios/test_preprocesado.py` | 6 | 0 | 0 |
| `tests/unitarios/test_propiedades.py` | 6 | 0 | 0 |
| `tests/unitarios/test_repositorio.py` | 9 | 0 | 0 |
| `tests/unitarios/test_snapshot.py` | 4 | 0 | 0 |
| `tests/unitarios/test_web.py` | 6 | 0 | 0 |
| **Total (140)** | **135** | **0** | **5** |

### Cobertura de código

| Módulo | Líneas | Ramas |
|---|---:|---:|
| `__init__.py` | 100 % | 100 % |
| `config.py` | 100 % | 100 % |
| `datos/__init__.py` | 100 % | 100 % |
| `datos/generador.py` | 83 % | 78 % |
| `datos/repositorio.py` | 100 % | 100 % |
| `datos/repositorio_sql.py` | 100 % | 100 % |
| `entrenar.py` | 75 % | 75 % |
| `imagenes.py` | 77 % | 95 % |
| `metricas.py` | 94 % | 83 % |
| `modelos/__init__.py` | 100 % | 100 % |
| `modelos/regresor.py` | 100 % | 100 % |
| `preprocesado.py` | 100 % | 100 % |
| `visualizacion.py` | 100 % | 100 % |
| `web.py` | 92 % | 75 % |
| **Total** | **88.9 %** | **87.2 %** |

### Escenarios BDD

| Característica | Escenarios | Superados |
|---|---:|---:|
| Limpieza de lecturas de sensores | 6 | 6 |
| Consultar las lecturas de una parcela | 5 | 5 |
| Media aritmética de las lecturas de un sensor | 7 | 7 |
| Redimensionar las fotos de las muestras de suelo | 6 | 6 |
| Validación del formulario de estimación | 5 | 5 |

### Pruebas E2E (Playwright)

| Prueba | Resultado |
|---|---|
| `test_un_suelo_bueno_da_calidad_alta` (ejemplo) | PASSED |
| `test_un_ph_fuera_de_rango_muestra_un_error` (ejemplo) | PASSED |
| `test_un_suelo_malo_da_calidad_baja` (E2E-1) | PASSED |
| `test_el_formulario_conserva_variedad_y_orientacion` (E2E-2) | PASSED |
| `test_un_texto_en_un_campo_numerico_muestra_error` (E2E-3) | PASSED |
| `test_salud_responde_ok_y_el_pie_muestra_la_version` (E2E-4) | PASSED |
