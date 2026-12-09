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
def test_evaluar_prediccion_perfecta():
    metricas = evaluar([10, 20, 30, 40], [10, 20, 30, 40])
    assert metricas["mae"] == 0
    assert metricas["rmse"] == 0
    assert metricas["r2"] == 1


# PRÁCTICA EST-9 · error_medio_por_parcela calcula el error medio de cada parcela
def test_error_medio_por_parcela_calcula_cada_parcela():
    resultado = error_medio_por_parcela(
        ["P01", "P01", "P02"], [10, 20, 30], [12, 16, 30], ["P01", "P02"]
    )
    assert resultado == {"P01": pytest.approx(3.0), "P02": pytest.approx(0.0)}


# PRÁCTICA EST-10 · error_medio_por_parcela devuelve NaN en una parcela sin predicciones
def test_error_medio_por_parcela_sin_predicciones_da_nan():
    resultado = error_medio_por_parcela(["P01"], [10], [12], ["P01", "P02"])
    assert resultado["P01"] == pytest.approx(2.0)
    assert math.isnan(resultado["P02"])
