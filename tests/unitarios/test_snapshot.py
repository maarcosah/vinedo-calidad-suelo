"""Pruebas snapshot (syrupy): se compara el resultado con una «foto» guardada en __snapshots__/.

- Primera vez (o tras un cambio intencionado):  pytest tests/unitarios/test_snapshot.py --snapshot-update
- Si el resultado cambia sin querer, la prueba falla y muestra la diferencia.
"""

import math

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
def test_snapshot_de_error_por_parcela_con_nan(snapshot):
    resultado = error_medio_por_parcela(
        ["P01", "P01", "P02"], [70.0, 80.0, 65.0], [72.5, 79.0, 60.0], ["P01", "P02", "P03"]
    )
    # NaN != NaN, así que se guarda como texto para que la foto sea comparable
    assert {p: ("NaN" if math.isnan(v) else v) for p, v in resultado.items()} == snapshot


# PRÁCTICA SNA-2 · snapshot del tamaño y los rasgos de un mosaico de imágenes de colores sólidos
def test_snapshot_de_mosaico_de_colores_solidos(tmp_path, snapshot):
    colores = [(200, 0, 0), (0, 200, 0), (0, 0, 200)]
    rutas = []
    for i, color in enumerate(colores):
        ruta = tmp_path / f"color_{i}.png"
        Image.new("RGB", (5, 5), color).save(ruta)
        rutas.append(ruta)
    mosaico = crear_mosaico(rutas, columnas=2, tamano=(4, 4))  # la 4.ª celda queda en blanco
    assert {"tamano": mosaico.size, "rasgos": rasgos_imagen(mosaico)} == snapshot
