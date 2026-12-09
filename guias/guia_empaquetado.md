# Guía de empaquetado, versionado y distribución (Parte G)

Un componente solo es reutilizable si **otras personas pueden instalarlo** sin copiar ficheros a mano y **saber qué versión tienen**. En esta parte lo empaquetas, lo versionas con **versionado semántico** y lo distribuyes de tres formas.

**Tiempo estimado:** 30 min · **Rama:** una por versión (`release/v0.1.1`, `release/v0.2.0`)

---

## 1. Versionado semántico: `MAYOR.MENOR.PARCHE`

| Número | Sube cuando… | Ejemplo |
|---|---|---|
| **MAYOR** | Hay cambios **incompatibles**: el código de quien te usa puede dejar de funcionar | `1.4.2 → 2.0.0` |
| **MENOR** | Añades funcionalidad **compatible** | `1.4.2 → 1.5.0` |
| **PARCHE** | Corriges un error **sin añadir funcionalidad** | `1.4.2 → 1.4.3` |

Al subir MAYOR se ponen a 0 MENOR y PARCHE; al subir MENOR se pone a 0 PARCHE. Mientras el MAYOR es `0` (`0.y.z`) el componente se considera **en desarrollo inicial**: aquí `0.1.0` es la «primera versión funcional».

**Las versiones publicadas son inmutables:** una vez publicada `0.1.1`, **no se modifica**. Si te equivocas, publicas `0.1.2`.

## 2. Los metadatos del componente

La información del paquete vive en `pyproject.toml`. Ábrelo y revisa:

| Campo | Qué es |
|---|---|
| `name` | Nombre con el que se instala (`pip install calidad_suelo`) |
| `dynamic = ["version"]` + `[tool.setuptools.dynamic]` | La versión **no se escribe aquí**: se lee de `calidad_suelo/__init__.py` |
| `dependencies` | Qué instala `pip` **automáticamente** junto al componente |
| `[project.scripts]` | Comandos que se instalan (`calidad-suelo-entrenar`) |
| `license`, `authors`, `[project.urls]` | Quién es, licencia y dónde está el repositorio |

**Tarea:** rellena `authors` (tu nombre), `[project.urls]` (la URL de **tu** repositorio) y el nombre en `LICENSE`.

> ❓ **¿Por qué la versión está en un solo sitio?** Si estuviera en `pyproject.toml` **y** en `__init__.py`, antes o después diferirían. Así hay una única fuente de verdad y `calidad_suelo.__version__` siempre coincide con lo instalado.

## 3. Construir los paquetes

```bash
python -m pip install build twine         # o: uv sync --group publicacion
python -m build                           # o: uv build
python -m twine check dist/*
python -m zipfile -l dist/*.whl           # lista el contenido del wheel
```

Se crea la carpeta `dist/` (que **no** se sube a Git) con dos ficheros:

| Fichero | Qué es |
|---|---|
| `calidad_suelo-0.1.0-py3-none-any.whl` | **Wheel**: paquete ya construido, listo para instalar (rápido) |
| `calidad_suelo-0.1.0.tar.gz` | **sdist**: código fuente para construir en destino |

`twine check` valida los metadatos y que el `README` se mostraría bien en un índice como PyPI.

📸 **G1:** `python -m build` y `twine check` con `PASSED`. 📸 **G2:** el contenido del wheel.

**Preguntas:** ¿están `tests/`, `scripts/` o `ejercicios/` dentro del wheel? ¿Por qué? ¿Dónde se decide qué entra (`[tool.setuptools.packages.find]`)? ¿Qué fichero de licencia viaja con el paquete?

## 4. Instalar el wheel en un entorno limpio

La prueba definitiva es instalarlo **donde no existe tu código fuente**.

```bash
# Linux / macOS
python -m venv /tmp/prueba_whl
/tmp/prueba_whl/bin/python -m pip install dist/calidad_suelo-0.1.0-py3-none-any.whl
cd /tmp                                                   # ¡salir de la carpeta del proyecto!
/tmp/prueba_whl/bin/python -c "import calidad_suelo; print(calidad_suelo.__version__, calidad_suelo.__file__)"
/tmp/prueba_whl/bin/calidad-suelo-entrenar --help
```

```powershell
# Windows (PowerShell)
python -m venv $env:TEMP\prueba_whl
& "$env:TEMP\prueba_whl\Scripts\python.exe" -m pip install dist\calidad_suelo-0.1.0-py3-none-any.whl
cd $env:TEMP
& "$env:TEMP\prueba_whl\Scripts\python.exe" -c "import calidad_suelo; print(calidad_suelo.__version__, calidad_suelo.__file__)"
& "$env:TEMP\prueba_whl\Scripts\calidad-suelo-entrenar.exe" --help
```

⚠️ **Trampa clásica:** si haces el `import` **desde la carpeta del proyecto**, Python usa tu código fuente (la carpeta actual va primero en `sys.path`) y *parece* que funciona aunque el paquete no esté bien instalado. Comprueba que la ruta de `calidad_suelo.__file__` contiene **`site-packages`**.

📸 **G3:** la ruta con `site-packages` y la versión.

## 5. Versionado semántico en la práctica

### 5.1 Clasifica estos cambios

Para cada cambio, indica **MAYOR, MENOR o PARCHE** y **justifícalo en una frase** (apartado correspondiente del informe). Parte siempre de la versión `1.2.3`.

| N.º | Cambio | Versión resultante |
|---:|---|---|
| 1 | Se corrige una errata en el mensaje de error de `media` | |
| 2 | Se añade el método `RepositorioLecturas.parcelas()` | |
| 3 | `evaluar` pasa a llamarse `evaluar_modelo`, sin dejar el nombre antiguo | |
| 4 | Se añade un parámetro **opcional** `semilla` a `guardar_muestras` | |
| 5 | `error_medio_por_parcela` devuelve `None` (en lugar de `NaN`) en parcelas sin datos | |
| 6 | Se acelera `filtrar_valores_imposibles` sin cambiar sus resultados | |
| 7 | Se deja de dar soporte a Python 3.10 (`requires-python = ">=3.11"`) | |
| 8 | Se añade un tercer tipo de modelo, `"gradiente"`, a `RegresorCalidadSuelo` | |
| 9 | Se corrige un defecto: `generar_imagen_muestra` devuelve en silencio una imagen **vacía** con tamaño `(0, 5)` y da un error confuso de NumPy con `(-3, 4)` | |
| 10 | Se sube la dependencia mínima `pandas>=2.2` a `pandas>=2.3` sin tocar la API | |

Los casos **5, 7 y 10** son discutibles: razona tu respuesta y qué **política** seguirías.

### 5.2 Publica dos versiones nuevas

Cada versión recorre el **ciclo completo** de la unidad: desarrollo → pruebas (nuevas y de regresión) → documentación → versión → publicación.

**`v0.1.1` (PARCHE)** · cambio **9** de la tabla:

1. `git switch main && git pull && git switch -c release/v0.1.1`
2. Primero **reproduce el defecto** en la consola: `generar_imagen_muestra(20, 2.0, tamano=(0, 5))` devuelve una imagen vacía sin avisar, y con `(-3, 4)` NumPy da un error poco claro. Haz que lance un `ValueError` con un mensaje que contenga *«positivos»* si el ancho o el alto no son positivos. **Primero escribe la prueba** (que falle) y luego el código.
3. Ejecuta **toda** la batería (regresión).
4. Cambia `__version__ = "0.1.1"` en `calidad_suelo/__init__.py`.
5. Añade una sección `## [0.1.1]` a `CHANGELOG.md` (*Corregido*).
6. Commit, push, Pull Request, fusión. Etiqueta (apartado 7).

**`v0.2.0` (MENOR)** · cambio **2** de la tabla:

1. Rama `release/v0.2.0`.
2. Añade `RepositorioLecturas.parcelas() -> list[str]`: lista **ordenada y sin repetidos** de los `parcela_id`. Con **prueba estándar, docstring y un caso límite** (fichero sin filas).
3. Actualiza el `README` (API pública) y el `CHANGELOG` (*Añadido*).
4. `__version__ = "0.2.0"`, regresión completa, PR, fusión y etiqueta.

Después de cada versión, **reconstruye** (`python -m build`) y comprueba que el wheel se llama `calidad_suelo-0.1.1-py3-none-any.whl` / `calidad_suelo-0.2.0-py3-none-any.whl`: el nombre sale de `__version__`.

## 6. El CHANGELOG

Guarda la historia legible por personas (formato *Keep a Changelog*): una sección por versión, de la más reciente a la más antigua, con **Añadido**, **Cambiado**, **Corregido** o **Eliminado**.

```markdown
## [0.2.0]
### Añadido
- `RepositorioLecturas.parcelas()` devuelve las parcelas disponibles.

## [0.1.1]
### Corregido
- `generar_imagen_muestra` lanza `ValueError` si el tamaño no es positivo.
```

## 7. Etiquetas (*tags*) de Git

Una etiqueta marca **para siempre** un commit como una versión.

```bash
git switch main && git pull
git tag -a v0.1.1 -m "Valida el tamaño en generar_imagen_muestra"
git push origin v0.1.1
git tag -l                       # lista las etiquetas
git show v0.1.1                  # qué commit marca
```

- Usa **etiquetas anotadas** (`-a`) y el prefijo `v`.
- **Nunca muevas ni borres** una etiqueta ya publicada.
- La etiqueta se pone en `main` **después** de fusionar el Pull Request.

📸 **G4:** `git tag -l` con `v0.1.0`, `v0.1.1` y `v0.2.0`, y la sección del `CHANGELOG`.

## 8. Distribuir el componente

### 8.1 Desde una etiqueta de Git (sin publicar en ningún índice)

En un **entorno limpio**, instala una versión **concreta** directamente desde GitHub:

```bash
python -m pip install "git+https://github.com/<usuario>/vinedo-calidad-suelo.git@v0.1.1"
python -c "import calidad_suelo; print(calidad_suelo.__version__)"      # 0.1.1
python -m pip install "git+https://github.com/<usuario>/vinedo-calidad-suelo.git@v0.2.0"
python -m pip list | grep calidad                                       # (Windows: | findstr calidad)
```

Cambiar de `@v0.1.1` a `@v0.2.0` **actualiza** el componente. Requiere que el repositorio sea accesible (público, o con credenciales configuradas).

📸 **G5:** las dos instalaciones con la versión mostrada.

### 8.2 Como *Release* de GitHub

En GitHub: *Releases* → *Draft a new release* → elige la etiqueta (por ejemplo `v0.2.0`) → pega la sección del `CHANGELOG` → **adjunta** el `.whl` y el `.tar.gz` de `dist/` → *Publish*. Después, instala el wheel desde su URL:

```bash
python -m pip install https://github.com/<usuario>/vinedo-calidad-suelo/releases/download/v0.2.0/calidad_suelo-0.2.0-py3-none-any.whl
```

📸 **G6:** la página de la *Release* con los ficheros adjuntos.

### 8.3 (Opcional) En un índice de paquetes: TestPyPI

**TestPyPI** (<https://test.pypi.org>) es una copia de PyPI **para pruebas**.

1. Crea una cuenta en TestPyPI y un **token de API** (*Account settings → API tokens*).
2. El nombre debe ser **único en todo el índice**: en `pyproject.toml` cambia `name` a `calidad-suelo-<tu-usuario-de-github>`. (El paquete que se importa sigue siendo `calidad_suelo`.)
3. Construye y sube:
   ```bash
   python -m build
   python -m twine upload --repository testpypi dist/*      # usuario: __token__   ·   contraseña: el token (pypi-...)
   ```
4. Instala desde allí en un entorno limpio:
   ```bash
   python -m pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ calidad-suelo-<tu-usuario>
   ```

⚠️ **Nunca subas el token a Git.** ⚠️ Una combinación *nombre + versión* **no se puede volver a subir**, ni siquiera borrándola: si te equivocas, sube la siguiente versión. Esa es la razón de que las versiones sean inmutables.

📸 **G7 (opcional):** la página del proyecto en TestPyPI y la instalación.

## 9. Evidencias de esta parte

| Id | Qué debe verse | Obligatoria |
|---|---|---|
| G1 | `build` + `twine check` con `PASSED` | ✔ |
| G2 | Contenido del wheel | ✔ |
| G3 | Instalación en entorno limpio desde **otro directorio** (`site-packages`) | ✔ |
| G4 | Tabla de clasificación SemVer y `git tag -l` con 3 etiquetas | ✔ |
| G5 | Instalación desde etiqueta de Git (`@v0.1.1` y `@v0.2.0`) | ✔ |
| G6 | Release de GitHub con los ficheros adjuntos | ✔ |
| G7 | TestPyPI | opcional |

## 10. Preguntas para el informe

1. ¿Qué diferencia hay entre **wheel** y **sdist**? ¿Cuándo preferirías cada uno?
2. ¿Qué ventaja tiene instalar **desde una etiqueta** frente a instalar «lo último de `main`»?
3. ¿Por qué una versión publicada **no se puede modificar**? ¿Qué problemas causaría hacerlo?
4. Un compañero depende de tu componente. Cambias el nombre de una función pública: ¿qué versión publicas y qué escribes en el `CHANGELOG`? ¿Cómo podrías **evitar** romperle (pista: *deprecación*)?
5. ¿Qué es lo que **no** debe incluir un paquete publicado (datos, secretos, entornos virtuales…)?
