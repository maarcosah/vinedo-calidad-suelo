# Historial de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [Versionado Semántico](https://semver.org/lang/es/).

## [Sin publicar]

## [0.2.0] - 2026-12-09

### Añadido
- `RepositorioLecturas.parcelas()` devuelve la lista ordenada y sin repetidos de las parcelas con lecturas (vacía si el fichero no tiene filas).

## [0.1.1] - 2026-12-09

### Corregido
- `generar_imagen_muestra` lanza `ValueError` («positivos») si el ancho o el alto no son positivos. Antes devolvía en silencio una imagen vacía con `(0, 5)` y daba un error confuso de NumPy con `(-3, 4)`.

## [0.1.0] - 2026-12-09

Primera versión funcional, probada y documentada.

### Añadido
- Implementación de `redimensionar`, `rasgos_imagen` y `crear_mosaico` (imágenes con Pillow).
- Batería de pruebas: unitarias (estándar, parametrizadas, mocks, excepciones, propiedades, snapshot y doctests), integración con fixtures y Testcontainers, BDD con pytest-bdd y E2E con Playwright. Cobertura del 87 %.
- Guía de desarrollador en el `README.md` y docstrings en todos los elementos públicos.
- `seaborn` declarado como dependencia (`requirements.txt`, `pyproject.toml`, `uv.lock`).

### Corregido
- Error de sintaxis en `RepositorioLecturas.filtrar_por_parcela`.
- Formato de fecha al cargar las lecturas (`%Y-%m-%d`).
- Nombre de la columna `conductividad_ds_m` en `config.COLUMNAS_NUMERICAS`.
- `preparar_matriz` elimina los nulos de `X` e `y` a la vez (mismo índice).
- `filtrar_valores_imposibles` usa «o» (`|`) en la máscara de rangos.
- `media` lanza `ValueError` con una lista vacía y `error_medio_por_parcela` devuelve `NaN` en parcelas sin predicciones.
- `dividir_y_escalar` ajusta el escalador solo con el entrenamiento (sin fuga de datos) y valida `test_size`.

[Sin publicar]: https://github.com/maarcosah-fp/vinedo-calidad-suelo/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/maarcosah-fp/vinedo-calidad-suelo/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/maarcosah-fp/vinedo-calidad-suelo/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/maarcosah-fp/vinedo-calidad-suelo/releases/tag/v0.1.0
