# Guía de pruebas (Parte E)

Aquí aprendes a **probar un componente de software** con las herramientas habituales del ecosistema Python. Cada tipo de prueba tiene **ejemplos resueltos** (léelos, ejecútalos y *rómpelos* a propósito) y **prácticas** que escribes tú.

## 0. Mapa de herramientas

| Tipo de prueba | Herramienta | Carpeta | Comando |
|---|---|---|---|
| Unitaria · estándar | `pytest` | `tests/unitarios/` | `python -m pytest tests/unitarios -v` |
| Unitaria · parametrizada | `@pytest.mark.parametrize` | `tests/unitarios/test_parametrizado.py` | `python -m pytest tests/unitarios/test_parametrizado.py -v` |
| Unitaria · con mocks | `unittest.mock` | `tests/unitarios/test_mocks.py` | `python -m pytest tests/unitarios/test_mocks.py -v` |
| Unitaria · de excepciones | `pytest.raises` | `tests/unitarios/test_excepciones.py` | `python -m pytest tests/unitarios/test_excepciones.py -v` |
| Unitaria · por propiedades | `hypothesis` | `tests/unitarios/test_propiedades.py` | `python -m pytest tests/unitarios/test_propiedades.py -v` |
| Unitaria · snapshot | `syrupy` | `tests/unitarios/test_snapshot.py` | `python -m pytest tests/unitarios/test_snapshot.py -v` |
| Unitaria · doctests | `doctest` vía `pytest` | dentro de los docstrings | `python -m pytest --doctest-modules calidad_suelo -v` |
| Integración | `pytest` + fixtures | `tests/integracion/test_pipeline.py` | `python -m pytest tests/integracion -v` |
| Integración con BD real | `testcontainers` | `tests/integracion/test_bd_contenedor.py` | `python -m pytest -m docker -v` |
| Casos de prueba (BDD) | `pytest-bdd` | `tests/bdd/` | `python -m pytest tests/bdd -v` |
| Funcional / E2E | `playwright` | `tests/e2e/` | `python -m pytest -m e2e --browser chromium -v` |
| Cobertura | `pytest-cov` | — | `python -m pytest --cov=calidad_suelo --cov-report=term-missing` |

> Por defecto `pytest` **no** ejecuta las pruebas `e2e` (necesitan un navegador). Se activan con `-m e2e`. Las pruebas `docker` se saltan solas si no hay Docker.

### Cómo se trabaja con los ejemplos y las prácticas

1. **Lee** el ejemplo resuelto y su comentario.
2. **Ejecútalo** y comprueba que pasa.
3. **Rómpelo:** cambia un valor esperado o el código y observa cómo falla y qué mensaje da.
4. **Escribe tu práctica** en el hueco `# PRÁCTICA XXX-n` del mismo fichero. Cada hueco indica qué probar.

Cada práctica tiene un identificador (`EST-1`, `PAR-2`, `MOC-3`…). El **catálogo completo** está en el apartado 9, y los **mínimos exigidos** en el 10.

Estructura de una buena prueba: **Preparar → Actuar → Comprobar** (*Arrange – Act – Assert*).

---

## 1. Pruebas unitarias

Una prueba unitaria comprueba **una pieza pequeña y aislada** (una función o un método), es rápida y no depende de ficheros, red ni bases de datos.

### 1.1 Estándar
Una entrada, un resultado esperado, un `assert`.

```python
def test_media_normal():
    assert media([7, 8, 9]) == 8.0
```

- **Ejemplos resueltos:** `test_metricas.py::test_media_normal`, `test_modelo.py::test_entrenar_y_predecir…`, `test_imagenes.py::test_rasgos_de_un_color_solido`.
- **Prácticas:** `EST-1` … `EST-16`.
- **Recuerda:** nombra la prueba para que explique el caso (`test_<qué>_<cuándo>_<resultado>`); una idea por prueba; para decimales usa `pytest.approx(...)`.

### 1.2 Parametrizada
El **mismo test** con muchos casos. Cada caso se ejecuta (y falla) por separado.

```python
@pytest.mark.parametrize("valores, esperado", [
    pytest.param([7, 8, 9], 8.0, id="normal"),
    pytest.param([10], 10.0, id="un_solo_valor"),
])
def test_media_parametrizada(valores, esperado):
    assert media(valores) == esperado
```

- **Ejemplos resueltos:** `test_parametrizado.py` → `test_media_parametrizada` y `test_filtrar_humedad_en_los_limites` (valores justo en la **frontera** de un rango).
- **Prácticas:** `PAR-1` … `PAR-4`.
- **Recuerda:** usa `id=`/`ids=` para que el informe diga *«justo_bajo_cero»* y no *«-0.01-False»*; es ideal para **valores límite**.

### 1.3 Con mocks (`unittest.mock`)
Sustituyes una dependencia lenta, externa o con efectos secundarios por un **doble** que controlas, y compruebas **cómo se usa**.

```python
with patch("calidad_suelo.entrenar.RepositorioLecturas", return_value=repositorio) as clase:
    ejecutar("datos_falsos.csv", tmp_path)
clase.assert_called_once_with("datos_falsos.csv")
```

| Herramienta | Para qué |
|---|---|
| `MagicMock()` | Objeto que acepta cualquier llamada |
| `mock.return_value = x` | Lo que devuelve |
| `side_effect=OSError("…")` | Hacer que **lance una excepción** (simular fallos) |
| `patch("modulo.nombre")` | Sustituye `nombre` **durante el `with`** |
| `assert_called_once()`, `assert_called_once_with(...)`, `assert_not_called()`, `call_count` | Verificar el uso |
| `wraps=funcion_real` | El mock **deja pasar** la llamada a la función real, pero la registra |

⚠️ **La regla del `patch`: se parchea donde se USA, no donde se define.** `ejecutar` hace `from .datos.repositorio import RepositorioLecturas`, así que el nombre vive en `calidad_suelo.entrenar`: `patch("calidad_suelo.entrenar.RepositorioLecturas")`. Parchear `calidad_suelo.datos.repositorio.RepositorioLecturas` **no tendría efecto**.

- **Ejemplos resueltos:** `test_mocks.py` → `test_ejecutar_usa_el_repositorio…` y `test_cargar_imagen_propaga_el_error…` (simula un fallo de Pillow).
- **Prácticas:** `MOC-1` … `MOC-4`.
- **Recuerda:** no abuses: un test con demasiados mocks comprueba los mocks, no tu código.

### 1.4 De excepciones
Comprueba que **los errores se lanzan**, con el tipo y el mensaje correctos.

```python
with pytest.raises(ValueError, match="no soportado"):
    RegresorCalidadSuelo(tipo="red_neuronal")
```

- **Ejemplos resueltos:** `test_excepciones.py` (3 ejemplos: `match`, inspeccionar `excinfo`, excepción estándar).
- **Prácticas:** `EXC-1` … `EXC-6`.
- **Recuerda:** `match` es una **expresión regular**: si el mensaje tiene paréntesis o puntos, escápalos (`re.escape`). Si el código **no** lanza nada, el test **falla**.

### 1.5 Por propiedades (`hypothesis`)
En vez de elegir ejemplos a mano, describes una **regla que debe cumplirse para cualquier entrada** y la librería genera cientos de casos, incluidos los raros que no se te ocurrirían. Si encuentra un fallo, lo **reduce** al caso mínimo.

```python
@given(st.lists(numeros, min_size=1, max_size=50))
def test_la_media_esta_entre_el_minimo_y_el_maximo(valores):
    assert min(valores) - 1e-6 <= media(valores) <= max(valores) + 1e-6
```

Propiedades típicas: **invariantes** («el tamaño siempre es el pedido»), **idempotencia** (aplicar dos veces = una), **monotonía**, **ida y vuelta**.

- **Ejemplos resueltos:** `test_propiedades.py` → la media y `redimensionar`.
- **Prácticas:** `PRO-1` … `PRO-4`.
- **Recuerda:** el perfil de `conftest.py` limita a 25 ejemplos por prueba; hypothesis guarda los fallos en `.hypothesis/` (no se sube a Git); con números decimales cuidado con los **errores de redondeo** (usa tolerancia).

### 1.6 Snapshot (`syrupy`)
Guardas una «**foto**» del resultado la primera vez; las siguientes veces se compara con ella. Útil cuando el resultado es **grande** o **difícil de escribir a mano**.

```python
def test_snapshot_de_evaluar(snapshot):
    assert evaluar([10, 20, 30, 40], [12, 18, 33, 39]) == snapshot
```

```bash
python -m pytest tests/unitarios/test_snapshot.py --snapshot-update   # crea o actualiza las fotos
```

Las fotos están en `tests/unitarios/__snapshots__/` y **se suben a Git**: un cambio en ellas debe ser **intencionado y revisado** (mira el `git diff`).

- **Ejemplos resueltos:** `test_snapshot.py` → métricas y rasgos de una imagen determinista.
- **Prácticas:** `SNA-1`, `SNA-2` (al hacerlas ejecuta `--snapshot-update` **una vez** y revisa el fichero generado).
- **Recuerda:** nunca hagas snapshot de datos **no deterministas** (aleatorios, fechas actuales, rutas absolutas). Si `--snapshot-update` «arregla» una prueba que fallaba, asegúrate de que el cambio era el esperado: **no es una forma de hacer pasar las pruebas**.

### 1.7 Doctests
Los **ejemplos del docstring** se ejecutan como pruebas. Así la documentación **nunca miente**.

```python
def media(valores):
    """...
    Examples:
        >>> media([7, 8, 9])
        8.0
    """
```

```bash
python -m pytest --doctest-modules calidad_suelo -v
```

- **Ejemplos resueltos:** `metricas.media` y `web.categoria`.
- **Prácticas** (añade una sección `Examples:` al docstring):

| Id | Función | Qué mostrar |
|---|---|---|
| `DOC-1` | `metricas.error_medio_por_parcela` | Un caso normal y una parcela sin lecturas (`math.isnan`) |
| `DOC-2` | `imagenes.redimensionar` | El `.size` resultante de redimensionar `Image.new("RGB", (10, 10))` |
| `DOC-3` | `imagenes.rasgos_imagen` | Los rasgos de `Image.new("RGB", (4, 4), (100, 150, 200))` |
| `DOC-4` | `datos.generador.generar_dataset` | La forma (`.shape`) de `generar_dataset(3, n_parcelas=1)` |

- **Recuerda:** la salida debe ser **exacta** y **determinista**; una línea `>>>` por instrucción; los espacios se normalizan (`NORMALIZE_WHITESPACE` está activado). Los doctests prueban **ejemplos**, no todos los casos.

---

## 2. Cobertura (`pytest-cov`)

Mide **qué líneas (y ramas) del código ejecutan tus pruebas**. No dice si las pruebas son *buenas*, pero sí qué código **nadie prueba**.

```bash
python -m pytest --cov=calidad_suelo --cov-branch --cov-report=term-missing
python -m pytest --cov=calidad_suelo --cov-report=html:informes/cobertura_html --cov-report=xml:informes/cobertura.xml
python -m pytest --cov=calidad_suelo --cov-fail-under=80        # falla si baja del 80 %
```

- La columna **`Missing`** lista las líneas sin cubrir: ahí están las pruebas que faltan.
- **Rama** (*branch*): un `if` tiene dos ramas; cubrir la línea no basta si nunca se prueba el `else`.
- **Objetivo: cobertura total ≥ 80 %** (la solución de referencia llega al 87 %). Los `main()` de línea de comandos son lo más difícil de cubrir: no hace falta.
- ⚠️ 100 % no significa «sin errores»: una prueba sin `assert` también «cubre» líneas. Por eso existe el ejercicio de la sección 8.

---

## 3. Casos de prueba con BDD (`pytest-bdd`)

BDD (*Behaviour-Driven Development*) escribe **el plan de pruebas en lenguaje natural**, de forma que lo entienda cualquier persona, y lo conecta con código. Cada caso de prueba son **dos ficheros**:

| Fichero | Qué es |
|---|---|
| `tests/bdd/features/<nombre>.feature` | El **plan de pruebas en lenguaje natural** (Gherkin) |
| `tests/bdd/test_<nombre>.py` | La **implementación en Python** de cada frase |

### 3.1 El fichero `.feature`

```gherkin
# language: es
Característica: Limpieza de lecturas de sensores
  Para que el modelo no aprenda de los fallos de los sensores
  Como analista de datos
  Quiero eliminar las lecturas con valores físicamente imposibles

  Antecedentes:
    Dado un conjunto de 4 lecturas con humedades 20, -1, 105 y 30

  Escenario: Se eliminan las humedades imposibles
    Cuando filtro los valores imposibles
    Entonces quedan 2 lecturas

  Esquema del escenario: Fronteras del rango de humedad
    Dado una única lectura con humedad <humedad>
    Cuando filtro los valores imposibles
    Entonces quedan <quedan> lecturas

    Ejemplos:
      | humedad | quedan |
      | -0.01   | 0      |
      | 100     | 1      |
```

| Palabra clave (español) | Significado |
|---|---|
| `# language: es` | **Obligatoria en la primera línea** para escribir en español |
| `Característica` | Qué funcionalidad se describe |
| `Antecedentes` | Pasos comunes a todos los escenarios |
| `Escenario` | Un caso de prueba concreto |
| `Esquema del escenario` + `Ejemplos` | El mismo escenario con una **tabla de datos** (`<parámetro>`) |
| `Dado` · `Cuando` · `Entonces` · `Y` · `Pero` | **Contexto** · **acción** · **resultado esperado** · continuación · contraste |

⚠️ **El primer paso de un escenario debe ser `Dado`, `Cuando` o `Entonces`** (nunca `Y`). Si empiezas con `Y`, pytest-bdd da un error al recoger las pruebas.

### 3.2 El fichero `.py`

```python
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("features/limpieza_lecturas.feature")      # enlaza TODOS los escenarios del .feature

@pytest.fixture
def contexto():
    return {}                                        # diccionario compartido entre los pasos

@given(parsers.parse("una única lectura con humedad {humedad:g}"))
def _(contexto, humedad):
    contexto["df"] = _lecturas([humedad])

@when("filtro los valores imposibles")
def _(contexto):
    contexto["resultado"] = filtrar_valores_imposibles(contexto["df"])

@then(parsers.parse("quedan {n:d} lecturas"))
def _(contexto, n):
    assert len(contexto["resultado"]) == n
```

- `parsers.parse("... {x:d} ...")` extrae valores del texto: `:d` entero, `:g` número (decimal o entero), sin sufijo = texto.
- El **texto del paso debe coincidir exactamente** con el del `.feature` (sin la palabra clave).
- Un paso se puede **reutilizar** en varios escenarios.

### 3.3 Cómo se enlazan con tu plan de pruebas

La tabla del plan de pruebas del informe (función · tipo de caso · entrada · esperado) se convierte en **escenarios**:

| Plan de pruebas (informe) | Escenario BDD |
|---|---|
| Caso **normal** | `Escenario:` con datos típicos |
| Casos **límite** | `Esquema del escenario:` con una tabla de `Ejemplos` |
| Caso de **error** | `Escenario:` cuyo `Entonces` comprueba que se produce el error |

### 3.4 Qué tienes que hacer
- **Ejemplos resueltos:** `limpieza_lecturas` y `validacion_formulario` (`.feature` + `.py`). Léelos juntos.
- **Prácticas (entregas el `.feature` y el `.py`):**

| Id | Funcionalidad | Escenarios mínimos |
|---|---|---|
| `BDD-1` | `metricas.media` | Normal · Esquema de casos límite (un valor, decimales, negativos) · Lista vacía = error |
| `BDD-2` | `imagenes.redimensionar` | Esquema de tamaños · Tamaño no positivo = error |
| `BDD-3` | `RepositorioLecturas.filtrar_por_parcela` | Parcela existente · Parcela inexistente (vacío) |

Nombra los ficheros `practica_<tema>.feature` y `test_practica_<tema>.py`. **Mínimo:** una funcionalidad completa con al menos **3 escenarios, uno de ellos un esquema**.

Informe para el PDF: `python -m pytest tests/bdd -v --cucumberjson=informes/bdd.json`.

---

## 4. Pruebas de integración

Comprueban que **varias piezas reales funcionan juntas**: lectura + limpieza + modelo + ficheros de resultados. Son más lentas y más realistas que las unitarias.

### 4.1 Con fixtures de `pytest`

Una **fixture** prepara (y limpia) lo que necesita una prueba. Se pide poniendo su nombre como parámetro.

```python
@pytest.fixture
def repositorio_sql(tmp_path, df_sintetico):
    repositorio = RepositorioSQL(f"sqlite:///{tmp_path / 'lecturas.db'}")
    repositorio.guardar(df_sintetico)
    yield repositorio          # <- lo que recibe la prueba
    repositorio.cerrar()       # <- limpieza al terminar
```

| Concepto | Ejemplo |
|---|---|
| `yield` | Lo de antes es preparación; lo de después, limpieza |
| `scope` | `function` (por defecto), `module`, `session`: cuántas veces se crea |
| Fixtures encadenadas | `repositorio_sql` usa `tmp_path` y `df_sintetico` |
| `tmp_path` / `tmp_path_factory` | Carpeta temporal única (de función / de módulo) |

- **Ejemplos resueltos:** `test_pipeline.py` (pipeline desde CSV y desde base de datos).
- **Prácticas:** `INT-1` (dataset límite de 30 filas), `INT-2` (fixture de módulo con tres pruebas).

### 4.2 Con una base de datos real: `Testcontainers`

`Testcontainers` **arranca un contenedor Docker** (aquí PostgreSQL), lo usa tu prueba y lo **destruye** al terminar. La prueba usa una base de datos **real**, no un sustituto.

**Requisitos:** Docker en marcha (Docker Desktop en Windows/macOS) y las librerías opcionales:

```bash
python -m pip install testcontainers psycopg2-binary          # (o: uv sync --group contenedores)
docker ps                                                     # debe responder sin error
python scripts/verificar_entorno.py                           # muestra si Docker está activo
python -m pytest tests/integracion/test_bd_contenedor.py -v
```

**Cómo funciona** (`test_bd_contenedor.py`):

1. La fixture `url_postgres` (`scope="session"`) arranca **un** contenedor `postgres:16-alpine` para toda la ejecución.
2. La fixture `url_bd` está **parametrizada**: cada prueba se ejecuta dos veces, con **SQLite** y con **PostgreSQL**.
3. Si no hay Docker, la variante PostgreSQL **se salta sola** (`SKIPPED`) y la de SQLite se ejecuta igualmente.

- **Ejemplos resueltos:** `test_guardar_y_cargar_conserva_los_datos` y `test_filtrar_por_parcela_equivale…`.
- **Prácticas:** `TC-1` (pipeline desde cada BD) y `TC-2` (SQL directo con `COUNT(*)`).

> ❓ **¿No tienes Docker?** Escribe igualmente `TC-1` y `TC-2`: se ejecutarán con SQLite y se saltarán con PostgreSQL. Documéntalo en el informe (captura de los `SKIPPED` con su motivo) y explica **qué aporta una base de datos real frente a SQLite** (tipos, concurrencia, dialecto SQL). Tu docente puede indicarte un equipo con Docker para una ejecución de comprobación.

---

## 5. Pruebas funcionales y de extremo a extremo (E2E) con Playwright

Una prueba **E2E** controla un **navegador real** igual que lo haría una persona: abre la página, rellena el formulario, pulsa el botón y comprueba lo que ve. Prueba **todo el sistema** a la vez (HTML + servidor + modelo).

**La aplicación:** `calidad_suelo/web.py` es una web mínima con un formulario que estima el índice de calidad de una parcela. Pruébala a mano antes:

```bash
python -m calidad_suelo.web            # abre http://127.0.0.1:5000
```

**Instalación (una sola vez):**

```bash
python -m pip install pytest-playwright          # (o: uv sync --group e2e)
python -m playwright install chromium            # descarga el navegador (~150 MB)
```

**Ejecución:**

```bash
python -m pytest -m e2e --browser chromium -v                 # sin ventana
python -m pytest -m e2e --headed --slowmo 400                 # viendo el navegador, más lento
python -m pytest -m e2e --tracing on --video on --screenshot on --output informes/playwright
python -m playwright show-trace informes/playwright/<prueba>/trace.zip    # visor de trazas
python -m playwright codegen http://127.0.0.1:5000            # graba tus clics y genera el código
```

**Localizadores recomendados** (de más a menos robusto): por **rol** y por **etiqueta**, como los vería una persona.

| Qué buscas | Código |
|---|---|
| Un botón | `page.get_by_role("button", name="Estimar calidad")` |
| Un campo por su etiqueta | `page.get_by_label("pH", exact=True).fill("7.0")` |
| Un desplegable | `page.get_by_label("Variedad").select_option("Garnacha")` |
| Un elemento marcado para pruebas | `page.get_by_test_id("resultado")` (atributo `data-testid`) |
| Comprobar (con **espera automática**) | `expect(page.get_by_test_id("categoria")).to_have_text("Calidad alta")` |

`expect(...)` **espera** hasta que la condición se cumple o se agota el tiempo: no necesitas `sleep`.

- **Ejemplos resueltos:** `test_un_suelo_bueno_da_calidad_alta` y `test_un_ph_fuera_de_rango_muestra_un_error`.
- **Prácticas:** `E2E-1` … `E2E-4`.
- **Evidencias:** captura/vídeo/traza de Playwright en `informes/playwright/`.

> ⚠️ Si `pytest -m e2e` dice que no encuentra el ejecutable del navegador, falta `python -m playwright install chromium`.

---

## 6. Los informes de pruebas

Todos los informes se guardan en la carpeta **`informes/`** (que **sí** se sube a Git). Un solo comando los genera:

```bash
python -m pytest \
  --junitxml=informes/junit.xml \
  --html=informes/pytest.html --self-contained-html \
  --cov=calidad_suelo --cov-branch --cov-report=xml:informes/cobertura.xml --cov-report=html:informes/cobertura_html \
  --cucumberjson=informes/bdd.json
python scripts/resumen_informes.py          # resumen en tablas Markdown, listo para pegar en tu informe
```

| Informe | Fichero | Para qué |
|---|---|---|
| Resultados (HTML) | `informes/pytest.html` | Se abre en el navegador: haz **captura** |
| Resultados (JUnit XML) | `informes/junit.xml` | Formato estándar para integración continua |
| Cobertura (HTML) | `informes/cobertura_html/index.html` | Líneas cubiertas en verde y sin cubrir en rojo |
| Cobertura (XML) | `informes/cobertura.xml` | Para herramientas |
| BDD (Cucumber JSON) | `informes/bdd.json` | Escenarios y pasos |
| E2E | `informes/playwright/` | Capturas, vídeos y trazas |

---

## 7. Diagnóstico de una prueba fallida (E1)

Al ejecutar `python -m pytest -v` por primera vez verás **varias pruebas fallidas**. Casi todas tienen **la misma causa raíz**: un solo error en el código puede romper pruebas de **tipos distintos** (unitarias, parametrizadas, BDD…).

1. Lee el valor **esperado** y el **obtenido**.
2. Agrupa los fallos: ¿cuántas **causas distintas** hay?
3. Ejecuta **solo una** prueba por causa: `python -m pytest ruta/fichero.py::nombre -v`.
4. **Depúrala** con *Debug Test* del panel *Testing* de VS Code.
5. Corrige el **código** (solo si la expectativa de la prueba estaba mal, corrige la prueba y justifícalo).
6. Ejecuta **todo** de nuevo (regresión).

Para el informe: tabla *prueba fallida → causa raíz → corrección*, y la respuesta a: **¿por qué corregir una causa arregla varias pruebas a la vez?**

## 8. ¿Detectan fallos tus pruebas? (prueba de mutación manual)

1. Introduce **un error intencionado** en el código (cambia `<` por `<=`, divide entre `len(valores) + 1`…).
2. Ejecuta las pruebas: **debe fallar al menos una**. Anota **cuáles** y de qué **tipo** (¿unitaria, BDD, propiedades?).
3. Revierte con `git restore <fichero>`.

Repite con un **segundo** error distinto. Si ninguna prueba falla, tus pruebas no protegen ese código: añade la que falta.

---

## 9. Catálogo de prácticas

Cada fila es un hueco `# PRÁCTICA <id>` en el fichero indicado. Se escribe **dentro de ese fichero**.

**Estándar** (16)

| Id | Qué probar | Fichero |
|---|---|---|
| `EST-1` | filtrar_por_parcela devuelve solo las filas de esa parcela | `test_repositorio.py` |
| `EST-2` | filtrar_por_parcela con una parcela que no existe devuelve un DataFrame vacío | `test_repositorio.py` |
| `EST-3` | cargar desde SQLite da el mismo número de filas que el DataFrame original | `test_repositorio.py` |
| `EST-4` | filtrar_valores_imposibles conserva los nulos | `test_preprocesado.py` |
| `EST-5` | preparar_matriz devuelve X e y con el mismo índice y sin nulos | `test_preprocesado.py` |
| `EST-6` | preparar_matriz codifica variedad y orientacion como columnas numéricas | `test_preprocesado.py` |
| `EST-7` | dividir_y_escalar respeta la proporción de prueba pedida | `test_preprocesado.py` |
| `EST-8` | evaluar con una predicción perfecta da MAE 0 y R² 1 | `test_metricas.py` |
| `EST-9` | error_medio_por_parcela calcula el error medio de cada parcela | `test_metricas.py` |
| `EST-10` | error_medio_por_parcela devuelve NaN en una parcela sin predicciones | `test_metricas.py` |
| `EST-11` | con la misma semilla el modelo da las mismas predicciones | `test_modelo.py` |
| `EST-12` | las importancias suman 1 y están ordenadas de mayor a menor | `test_modelo.py` |
| `EST-13` | guardar_muestras crea un fichero por cada fila | `test_imagenes.py` |
| `EST-14` | cargar_imagen devuelve una imagen RGB con el tamaño con el que se guardó | `test_imagenes.py` |
| `EST-15` | crear_mosaico tiene tamaño (columnas·ancho, filas·alto) | `test_imagenes.py` |
| `EST-16` | extraer_rasgos_carpeta devuelve una fila por imagen con su registro_id | `test_imagenes.py` |

**Parametrizadas** (4)

| Id | Qué probar | Fichero |
|---|---|---|
| `PAR-1` | categoria en los límites 69.99, 70, 79.99 y 80 | `test_parametrizado.py` |
| `PAR-2` | redimensionar con varios tamaños devuelve siempre el tamaño pedido | `test_parametrizado.py` |
| `PAR-3` | guardar_dataset escribe 1, 1 y 2 ficheros según el formato csv, sqlite o ambos | `test_parametrizado.py` |
| `PAR-4` | evaluar: el MAE de varios pares (real, predicho) conocidos | `test_parametrizado.py` |

**Con mocks** (4)

| Id | Qué probar | Fichero |
|---|---|---|
| `MOC-1` | con tipo="ridge" ejecutar NO llama a grafico_importancias | `test_mocks.py` |
| `MOC-2` | guardar llama a joblib.dump una vez con (modelo, ruta) y no escribe en disco | `test_mocks.py` |
| `MOC-3` | RepositorioSQL.cargar convierte la fecha usando una consulta simulada | `test_mocks.py` |
| `MOC-4` | generar_imagen_muestra se llama una vez por fila al guardar muestras (usa wraps) | `test_mocks.py` |

**De excepciones** (6)

| Id | Qué probar | Fichero |
|---|---|---|
| `EXC-1` | RepositorioSQL rechaza un nombre de tabla peligroso con ValueError | `test_excepciones.py` |
| `EXC-2` | generar_dataset lanza ValueError con 0 registros y con pct_nulos fuera de [0, 1) | `test_excepciones.py` |
| `EXC-3` | guardar_muestras lanza ValueError si el formato de imagen no es válido | `test_excepciones.py` |
| `EXC-4` | predecir sin entrenar lanza RuntimeError | `test_excepciones.py` |
| `EXC-5` | dividir_y_escalar lanza ValueError si test_size está fuera de (0, 1) | `test_excepciones.py` |
| `EXC-6` | preparar_matriz lanza KeyError si falta una columna necesaria | `test_excepciones.py` |

**Por propiedades** (4)

| Id | Qué probar | Fichero |
|---|---|---|
| `PRO-1` | evaluar(y, y) siempre da MAE 0 y RMSE 0, para cualquier lista | `test_propiedades.py` |
| `PRO-2` | filtrar_valores_imposibles es idempotente: filtrar dos veces = filtrar una | `test_propiedades.py` |
| `PRO-3` | categoria devuelve siempre una de tres etiquetas y nunca baja al subir el índice | `test_propiedades.py` |
| `PRO-4` | el filtrado nunca devuelve más filas de las que recibe | `test_propiedades.py` |

**Snapshot** (2)

| Id | Qué probar | Fichero |
|---|---|---|
| `SNA-1` | snapshot de error_medio_por_parcela con una parcela sin lecturas (NaN) | `test_snapshot.py` |
| `SNA-2` | snapshot del tamaño y los rasgos de un mosaico de imágenes de colores sólidos | `test_snapshot.py` |

**Integración (fixtures)** (2)

| Id | Qué probar | Fichero |
|---|---|---|
| `INT-1` | el pipeline no falla con un dataset límite de solo 30 filas (hay parcelas sin filas de prueba) | `test_pipeline.py` |
| `INT-2` | fixture de módulo que ejecuta el pipeline una vez y tres pruebas que revisan sus ficheros | `test_pipeline.py` |

**Testcontainers** (2)

| Id | Qué probar | Fichero |
|---|---|---|
| `TC-1` | el pipeline completo funciona leyendo desde la base de datos (SQLite y PostgreSQL) | `test_bd_contenedor.py` |
| `TC-2` | fixture de módulo que carga los datos y prueba un COUNT(*) y los nulos con SQL directo | `test_bd_contenedor.py` |

**E2E con Playwright** (4)

| Id | Qué probar | Fichero |
|---|---|---|
| `E2E-1` | un suelo claramente malo da «Calidad baja» | `test_web_e2e.py` |
| `E2E-2` | tras enviar, el formulario conserva la variedad y la orientación elegidas | `test_web_e2e.py` |
| `E2E-3` | un texto en un campo numérico muestra el error «debe ser un número» | `test_web_e2e.py` |
| `E2E-4` | el endpoint /salud responde «ok» y el pie de página muestra la versión | `test_web_e2e.py` |

Además: `DOC-1` … `DOC-4` (apartado 1.7), `BDD-1` … `BDD-3` (apartado 3.4) y `IMG-1` … `IMG-3` (Parte D).

## 10. Mínimos exigidos

| Tipo | Mínimo | Ids posibles |
|---|---:|---|
| Estándar | 4 (de al menos 2 ficheros distintos) | `EST-*` |
| Parametrizadas | 2 | `PAR-*` |
| Con mocks | 2 | `MOC-*` |
| De excepciones | 3 | `EXC-*` |
| Por propiedades | 2 | `PRO-*` |
| Snapshot | 2 | `SNA-*` |
| Doctests | 3 | `DOC-*` |
| Integración (fixtures) | 1 | `INT-*` |
| Testcontainers | 1 (se salta si no hay Docker) | `TC-*` |
| BDD | 1 funcionalidad: `.feature` + `.py`, ≥ 3 escenarios, 1 esquema | `BDD-*` |
| E2E | 2 | `E2E-*` |
| Cobertura total | ≥ 80 % (con ramas) | — |

Haz las que quieras de más: **no restan**, y practican.

## 11. Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| `fixture 'snapshot' not found` | Falta `syrupy`: `python -m pip install -r requirements.txt` |
| `StepError: First step in a scenario or background must start with 'Given', 'When' or 'Then', but got Y` | El escenario empieza con `Y`. Cámbialo por `Dado` |
| `StepDefinitionNotFoundError` | El texto del paso en el `.feature` no coincide con el del `.py` |
| Un `patch` no tiene efecto | Estás parcheando **donde se define** y no **donde se usa** (apartado 1.3) |
| `Snapshot ... does not exist` | Primera ejecución: `--snapshot-update` |
| Hypothesis dice `Flaky` o `DeadlineExceeded` | Ya hay perfil sin límite de tiempo en `conftest.py`; revisa que tu prueba no sea no determinista |
| `docker.errors.DockerException` | Docker no está en marcha; la variante PostgreSQL se salta sola |
| `Executable doesn't exist` (Playwright) | Falta `python -m playwright install chromium` |
| Las pruebas E2E no se ejecutan | Necesitan `-m e2e` (por defecto están excluidas) |
| `ModuleNotFoundError: calidad_suelo` | Ejecuta con `python -m pytest` desde la **raíz** del repositorio |
