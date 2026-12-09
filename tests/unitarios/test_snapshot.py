"""Pruebas snapshot (syrupy): se compara el resultado con una «foto» guardada en __snapshots__/.

- Primera vez (o tras un cambio intencionado):  pytest tests/unitarios/test_snapshot.py --snapshot-update
- Si el resultado cambia sin querer, la prueba falla y muestra la diferencia.
"""

from PIL import Image

from calidad_suelo.imagenes import crear_mosaico, rasgos_imagen
from calidad_suelo.metricas import error_medio_por_parcela, evaluar


# Ejemplo resuelto 1: un diccionario de métricas
def test_snapshot_de_evaluar(snapshot):
    assert evaluar([10, 20, 30, 40], [12, 18, 33, 39]) == snapshot


# Ejemplo resuelto 2: rasgos de una imagen determinista (el degradado de conftest.py)
def test_snapshot_de_rasgos_de_imagen(imagen_gradiente, snapshot):
    assert rasgos_imagen(imagen_gradiente) == snapshot


# PRÁCTICA SNA-1 · snapshot de error_medio_por_parcela con una parcela sin lecturas (NaN)
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA SNA-2 · snapshot del tamaño y los rasgos de un mosaico de imágenes de colores sólidos
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
