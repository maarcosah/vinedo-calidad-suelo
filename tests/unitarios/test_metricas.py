"""Pruebas estándar de las métricas."""

import math

import pytest

from calidad_suelo.metricas import error_medio_por_parcela, evaluar, media


def test_media_normal():
    assert media([7, 8, 9]) == 8.0


def test_media_lista_vacia_lanza_valueerror():
    with pytest.raises(ValueError, match="vacía"):
        media([])


# PRÁCTICA EST-8 · evaluar con una predicción perfecta da MAE 0 y R² 1
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-9 · error_medio_por_parcela calcula el error medio de cada parcela
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-10 · error_medio_por_parcela devuelve NaN en una parcela sin predicciones
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
