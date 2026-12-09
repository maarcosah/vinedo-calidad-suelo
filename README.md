# calidad_suelo · Guía de desarrollador

Componente de Python que estima el **índice de calidad del suelo (0-100)** de una parcela de viñedo a partir de las lecturas de sus sensores (humedad, pH, temperatura, conductividad, materia orgánica, nitrógeno y radiación), la altitud, la variedad y la orientación. Incluye la lectura de datos desde CSV, SQLite o cualquier base de datos de SQLAlchemy, la limpieza de fallos de sensor, un modelo de regresión (bosque aleatorio o Ridge), métricas, gráficos, el tratamiento de las fotos de las muestras con Pillow y una pequeña aplicación web. Está pensado para el equipo de datos de la cooperativa que tenga que **mantenerlo o ampliarlo**: decidir dónde regar o fertilizar es cosa de la aplicación que lo use.

> Versión actual: **0.2.0** · Python ≥ 3.10 · Licencia MIT · Historial en [`CHANGELOG.md`](CHANGELOG.md)

## 1. Entorno y dependencias

Todos los comandos se lanzan **desde la raíz del repositorio** (donde está `pyproject.toml`).

### Opción A · `venv` + `pip`

```bash
python -m venv venv
# Linux/macOS: source venv/bin/activate · Windows (PowerShell): venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt          # dependencias del componente y de las pruebas
python -m pip install -e .                         # el propio paquete, en modo editable
python -m pip install -r requirements-extra.txt    # opcional: Playwright, Testcontainers, build/twine, PDF
python -m playwright install chromium              # solo para las pruebas E2E
python scripts/verificar_entorno.py                # debe terminar con «Entorno correcto.»
```

Para reproducir **exactamente** mis versiones: `python -m pip install -r requirements.lock.txt`.

### Opción B · `uv`

```bash
uv sync                                            # crea .venv/ e instala dependencias + grupo dev
uv sync --group e2e --group contenedores --group publicacion   # grupos opcionales
uv run python -m playwright install chromium
uv run python scripts/verificar_entorno.py
```

| Fichero | Para qué sirve |
|---|---|
| `requirements.txt` | Lo que el proyecto **necesita** con pip (versiones mínimas) |
| `requirements.lock.txt` | Lo que hay instalado **exactamente** (`pip freeze`) |
| `requirements-extra.txt` | Dependencias opcionales por parte de la práctica |
| `pyproject.toml` | Metadatos del paquete, dependencias y grupos (`dev`, `e2e`, `contenedores`, `publicacion`) |
| `uv.lock` | Versiones exactas que resuelve `uv` (universal: válido para cada versión de Python) |

Para añadir una librería: `uv add <librería>` (actualiza `pyproject.toml` y `uv.lock`) o, con pip, instalarla y añadirla a mano a `requirements.txt` **y** a `pyproject.toml`.

> Si quieres que `uv` use la misma versión de Python que tu `venv`, fíjala con `uv python pin 3.12`.

## 2. Arquitectura

```mermaid
classDiagram
    direction LR
    class RepositorioLecturas {
        +Path ruta
        +cargar() DataFrame
        +filtrar_por_parcela(parcela_id) DataFrame
        +parcelas() list~str~
    }
    class RepositorioSQL {
        +str url
        +str tabla
        -Engine _motor
        +guardar(df) int
        +cargar() DataFrame
        +filtrar_por_parcela(parcela_id) DataFrame
        +cerrar()
    }
    class RegresorCalidadSuelo {
        +tuple TIPOS
        +str tipo
        +modelo
        +bool entrenado
        +entrenar(X, y) RegresorCalidadSuelo
        +predecir(X) ndarray
        +importancias() Series
        +guardar(ruta) Path
        +cargar(ruta)$ RegresorCalidadSuelo
    }
    class entrenar {
        <<módulo>>
        +ejecutar(ruta_datos, carpeta_salida, tipo, semilla, test_size, repositorio) dict
        +main()
    }
    class preprocesado {
        <<módulo>>
        +filtrar_valores_imposibles(df, rangos) DataFrame
        +preparar_matriz(df) tuple
        +dividir_y_escalar(X, y, test_size, semilla) tuple
    }
    entrenar ..> RepositorioLecturas : crea si no recibe repositorio
    entrenar ..> RepositorioSQL : puede recibirlo (misma interfaz)
    entrenar ..> preprocesado : usa
    entrenar ..> RegresorCalidadSuelo : crea, entrena y guarda
    RegresorCalidadSuelo *-- RandomForestRegressor : bosque
    RegresorCalidadSuelo *-- Ridge : ridge
```

`RepositorioLecturas` y `RepositorioSQL` tienen **la misma interfaz pública** (`cargar`, `filtrar_por_parcela`): `entrenar.ejecutar` acepta cualquiera de los dos sin saber de dónde vienen los datos. `RegresorCalidadSuelo` **compone** un estimador de scikit-learn y lo oculta detrás de una interfaz propia.

| Módulo | Responsabilidad |
|---|---|
| `config.py` | Constantes compartidas: semilla, columnas, objetivo y rangos físicos válidos |
| `datos/repositorio.py` | Leer las lecturas de un CSV o un SQLite y filtrar por parcela |
| `datos/repositorio_sql.py` | Lo mismo sobre cualquier base de datos de SQLAlchemy (SQLite, PostgreSQL…), con consultas parametrizadas |
| `datos/generador.py` | Generar datos sintéticos reproducibles (con nulos y valores imposibles) y guardarlos en CSV/SQLite |
| `imagenes.py` | Fotos de las muestras con Pillow: generar, guardar, cargar, redimensionar, rasgos de color y mosaico |
| `preprocesado.py` | Eliminar valores imposibles, construir `X`/`y` con *one-hot*, partir y escalar sin fuga de datos |
| `modelos/regresor.py` | `RegresorCalidadSuelo`: entrenar, predecir, importancias, guardar y cargar con joblib |
| `metricas.py` | Media, MAE/RMSE/R² y error medio por parcela |
| `visualizacion.py` | Gráficos PNG (real frente a predicho, importancias) con matplotlib/seaborn sin ventana |
| `entrenar.py` | Pipeline completo de línea de comandos: datos → limpieza → modelo → `resultados/` |
| `web.py` | Aplicación Flask con un formulario y una API JSON para estimar el índice |

## 3. API pública

| Elemento | Qué hace | Parámetros | Devuelve / errores |
|---|---|---|---|
| `RepositorioLecturas(ruta)` | Origen de datos CSV/SQLite | `ruta`: `.csv`, `.db` o `.sqlite` | — |
| `.cargar()` | Lee todas las lecturas | — | `DataFrame` con `fecha` datetime · `FileNotFoundError`, `ValueError` |
| `.filtrar_por_parcela(parcela_id)` | Lecturas de una parcela | `parcela_id`: `"P03"` | `DataFrame` (vacío si no existe) |
| `.parcelas()` *(desde 0.2.0)* | Parcelas con lecturas | — | `list[str]` ordenada y sin repetidos (vacía si no hay filas) |
| `RepositorioSQL(url, tabla="lecturas")` | Origen de datos SQLAlchemy | URL de SQLAlchemy, nombre de tabla | `ValueError` si la tabla no es un identificador |
| `.guardar(df)` · `.cargar()` · `.filtrar_por_parcela(id)` · `.cerrar()` | Escribir, leer, filtrar, liberar conexiones | — | nº de filas · `DataFrame` · `DataFrame` · — |
| `generar_dataset(n_registros=2000, n_parcelas=12, semilla=42, pct_nulos=0.03, pct_atipicos=0.01)` | Datos sintéticos | ver Apéndice B del enunciado | `DataFrame` · `ValueError` |
| `guardar_dataset(df, ruta, formato="csv")` | Guarda CSV, SQLite o ambos | `formato`: `csv`, `sqlite`, `ambos` | lista de rutas · `ValueError` |
| `filtrar_valores_imposibles(df, rangos=None)` | Quita filas fuera de rango (conserva nulos) | `rangos`: `{col: (min, max)}` | copia del `DataFrame` |
| `preparar_matriz(df)` | `X` con *one-hot* e `y` sin nulos | `df` limpio | `(X, y)` mismo índice · `KeyError` |
| `dividir_y_escalar(X, y, test_size=0.2, semilla=42)` | Partición y escalado ajustado solo con entrenamiento | `test_size` en (0, 1) | `(X_ent, X_pru, y_ent, y_pru, escalador)` · `ValueError` |
| `RegresorCalidadSuelo(tipo="bosque", semilla=42, n_arboles=200)` | Modelo de regresión | `tipo`: `bosque` o `ridge` | `ValueError` si el tipo no existe |
| `.entrenar(X, y)` · `.predecir(X)` | Ajusta · predice | matrices de entrada | `self` · `ndarray` · `RuntimeError` sin entrenar |
| `.importancias()` · `.guardar(ruta)` · `RegresorCalidadSuelo.cargar(ruta)` | Importancias (solo bosque) · persistencia joblib | — | `Series` ordenada · `Path` · regresor |
| `media(valores)` | Media aritmética | secuencia no vacía | `float` · `ValueError` («vacía») |
| `evaluar(y_real, y_pred)` | Métricas | dos secuencias de igual longitud | `{"mae", "rmse", "r2"}` · `ValueError` |
| `error_medio_por_parcela(parcelas, y_real, y_pred, todas_las_parcelas)` | MAE por parcela | — | `{parcela: error}` (`NaN` sin predicciones) |
| `generar_imagen_muestra(humedad_pct, materia_organica_pct, tamano=(64, 64), semilla=0)` | Foto sintética | — | `Image` RGB |
| `guardar_muestras(df, carpeta, tamano, formato="png")` · `cargar_imagen(ruta)` | Escribir / leer fotos | `png` o `jpg` | rutas · `Image` RGB · `ValueError`, `FileNotFoundError` |
| `redimensionar(imagen, tamano)` · `rasgos_imagen(imagen)` · `imagen_a_array(imagen)` | Copia redimensionada · color medio y brillo · array [0, 1] | — | `Image` · `dict` · `ndarray` · `ValueError` («positivos») |
| `extraer_rasgos_carpeta(carpeta)` · `crear_mosaico(rutas, columnas=4, tamano)` | Rasgos de todas las fotos · hoja de contactos | — | `DataFrame` · `Image` · `ValueError` |
| `ejecutar(ruta_datos, carpeta_salida="resultados", tipo="bosque", semilla=42, test_size=0.2, repositorio=None)` | Pipeline completo | — | resumen `dict` y ficheros en la carpeta |
| `crear_app(componentes=None)` · `validar_entrada(datos)` · `categoria(indice)` | App Flask · validación · etiqueta | — | `Flask` · `(entrada, error)` · `alta`/`media`/`baja` |

## 4. Ejemplos de uso

Los cuatro ejemplos se han ejecutado tal cual con 2000 registros y semilla 42; la salida mostrada es la real.

**Ejemplo 1 · Terminal: generar datos y entrenar**

```bash
python -m calidad_suelo.datos.generador --n-registros 2000 --semilla 42 --formato ambos
python -m calidad_suelo.entrenar --datos datos/suelo_vinedo.csv          # o --datos datos/suelo_vinedo.db
```

```text
{
  "mae": 2.24,
  "rmse": 2.8063,
  "r2": 0.8306
}
Resultados guardados en: resultados/
```

En `resultados/` quedan `modelo.joblib`, `metricas.json`, `real_vs_predicho.png` e `importancias.png`. Si instalas el paquete también tienes los comandos `calidad-suelo-entrenar` y `calidad-suelo-web`.

**Ejemplo 2 · Python: usar las piezas por separado**

```python
from calidad_suelo.datos.repositorio import RepositorioLecturas
from calidad_suelo.preprocesado import filtrar_valores_imposibles, preparar_matriz, dividir_y_escalar
from calidad_suelo.modelos.regresor import RegresorCalidadSuelo
from calidad_suelo.metricas import evaluar

df = filtrar_valores_imposibles(RepositorioLecturas("datos/suelo_vinedo.csv").cargar())
X, y = preparar_matriz(df)
X_ent, X_pru, y_ent, y_pru, escalador = dividir_y_escalar(X, y, test_size=0.2)
modelo = RegresorCalidadSuelo(tipo="bosque", n_arboles=200).entrenar(X_ent, y_ent)
print(evaluar(y_pru, modelo.predecir(X_pru)))   # {'mae': 2.24, 'rmse': 2.8063, 'r2': 0.8306}
print(modelo.importancias().head(3).round(3))   # humedad_pct 0.670 · temperatura_suelo_c 0.100 · ph 0.087
```

**Ejemplo 3 · Imágenes con Pillow**

```python
from calidad_suelo.imagenes import generar_imagen_muestra, rasgos_imagen, redimensionar

seco = generar_imagen_muestra(humedad_pct=8, materia_organica_pct=0.8, semilla=1)
humedo = generar_imagen_muestra(humedad_pct=40, materia_organica_pct=3.0, semilla=1)
print(rasgos_imagen(seco)["brillo"], rasgos_imagen(humedo)["brillo"])   # 121.64 60.04 (más húmedo, más oscuro)
print(redimensionar(humedo, (128, 32)).size)                            # (128, 32)
```

Desde la terminal: `python -m calidad_suelo.imagenes --datos datos/suelo_vinedo.csv --max 48` crea 48 fotos, `mosaico.png` y `rasgos.csv` en `datos/imagenes/`.

**Ejemplo 4 · API web**

```python
from calidad_suelo.web import crear_app, entrenar_componentes

cliente = crear_app(entrenar_componentes(n_registros=800)).test_client()
r = cliente.post("/api/predecir", json={
    "humedad_pct": 27, "ph": 7.0, "temperatura_suelo_c": 18, "conductividad_ds_m": 0.8,
    "materia_organica_pct": 3.0, "nitrogeno_mg_kg": 60, "radiacion_mj_m2": 15,
    "altitud_m": 300, "variedad": "Tempranillo", "orientacion": "Norte"})
print(r.status_code, r.get_json())     # 200 {'categoria': 'alta', 'indice': 86.66}
```

Con navegador: `python -m calidad_suelo.web` y abre <http://127.0.0.1:5000>.

## 5. Pruebas

| Tipo | Comando exacto | Última ejecución |
|---|---|---|
| Todas (sin E2E) | `python -m pytest -v` | 135 superadas · 5 saltadas (PostgreSQL sin Docker) |
| Unitarias | `python -m pytest tests/unitarios -v` | 95 superadas |
| Doctests | `python -m pytest --doctest-modules calidad_suelo -v` | 7 superados |
| Integración (fixtures) | `python -m pytest tests/integracion/test_pipeline.py -v` | 6 superadas |
| Integración con BD real (Testcontainers) | `python -m pytest tests/integracion/test_bd_contenedor.py -v` (o `-m docker`) | 5 superadas (SQLite) · 5 saltadas (PostgreSQL, sin Docker) |
| BDD | `python -m pytest tests/bdd -v --cucumberjson=informes/bdd.json` | 29 escenarios superados |
| E2E (Playwright) | `python -m pytest -m e2e --browser chromium -v` | 6 superadas |
| Cobertura | `python -m pytest --cov=calidad_suelo --cov-branch --cov-report=term-missing` | 89 % (88,9 % líneas · 87,2 % ramas) |
| Todos los informes | ver `guias/guia_pruebas.md`, apartado 6, y `python scripts/resumen_informes.py` | en `informes/` |

Con `uv`, antepón `uv run` (por ejemplo `uv run pytest -q`). Las pruebas E2E están excluidas por defecto (`addopts = "-m 'not e2e'"`).

## 6. Instalación y distribución

Las versiones siguen **Versionado Semántico** (`MAYOR.MENOR.PARCHE`): PARCHE corrige errores, MENOR añade funcionalidad compatible y MAYOR rompe la compatibilidad. Mientras el MAYOR sea `0` el componente está en desarrollo inicial. La versión vive solo en `calidad_suelo/__init__.py` y cada versión publicada tiene su etiqueta de Git (`v0.1.0`, `v0.1.1`, `v0.2.0`…).

```bash
# Desde el código fuente: construir el wheel y el sdist
python -m pip install build twine
python -m build && python -m twine check dist/*
python -m pip install dist/calidad_suelo-<versión>-py3-none-any.whl

# Desde una etiqueta de Git (versión concreta)
python -m pip install "git+https://github.com/maarcosah-fp/vinedo-calidad-suelo.git@v0.2.0"

# Desde la Release de GitHub
python -m pip install https://github.com/maarcosah-fp/vinedo-calidad-suelo/releases/download/v0.2.0/calidad_suelo-0.2.0-py3-none-any.whl
```

## 7. Historial de cambios

Se mantiene en [`CHANGELOG.md`](CHANGELOG.md).
