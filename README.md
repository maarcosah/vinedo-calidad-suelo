# calidad_suelo · Guía de desarrollador

> ✏️ **PLANTILLA — la completas en la Parte F.** Sustituye cada `TODO` por contenido propio y borra este aviso. La guía debe permitir que **otra persona** instale, entienda, use y pruebe el componente sin preguntarte nada.

**TODO 1 · Qué problema resuelve.** (3-4 líneas: qué predice, con qué datos, para quién es útil.)

> Versión actual: **TODO** · Python ≥ 3.10

## 1. Entorno y dependencias

**TODO 2.** Comandos **exactos** para crear el entorno con `venv + pip` y con `uv`, instalar las dependencias (incluidas las opcionales de `requirements-extra.txt` y los grupos de `pyproject.toml`) y comprobar que todo funciona (`scripts/verificar_entorno.py`).

## 2. Arquitectura

**TODO 3.** Diagrama de clases en **Mermaid** de `RepositorioLecturas`, `RepositorioSQL` y `RegresorCalidadSuelo` (atributos y métodos públicos) y cómo se relacionan con el módulo `entrenar`. Apóyate en lo que hiciste en la UD1.

````markdown
```mermaid
classDiagram
    class RepositorioLecturas {
        %% TODO
    }
```
````

Completa la tabla de módulos:

| Módulo | Responsabilidad |
|---|---|
| `datos/repositorio.py` | TODO |
| `datos/repositorio_sql.py` | TODO |
| `datos/generador.py` | TODO |
| `imagenes.py` | TODO |
| `preprocesado.py` | TODO |
| `modelos/regresor.py` | TODO |
| `metricas.py` | TODO |
| `visualizacion.py` | TODO |
| `entrenar.py` | TODO |
| `web.py` | TODO |

## 3. API pública

**TODO 4.** Tabla con las funciones y clases públicas: qué hace cada una, qué parámetros recibe y qué devuelve.

## 4. Ejemplos de uso

**TODO 5.** Al menos **tres ejemplos funcionales** (terminal, Python e imágenes). Ejecútalos antes de escribirlos: un ejemplo que no funciona es peor que no tener ejemplo.

## 5. Pruebas

**TODO 6.** Una tabla con **un comando exacto por tipo de prueba** (unitarias, doctests, integración, Testcontainers, BDD, E2E, cobertura) y el resultado de la última ejecución (nº de pruebas, saltadas y % de cobertura).

## 6. Instalación y distribución

**TODO 7.** Cómo instalar el componente: desde el `.whl`, desde la etiqueta de Git y (si lo has hecho) desde TestPyPI. Cómo se numeran las versiones.

## 7. Historial de cambios

Se mantiene en [`CHANGELOG.md`](CHANGELOG.md).
