"""Pruebas estándar del regresor."""

import numpy as np
import pytest

from calidad_suelo.modelos.regresor import RegresorCalidadSuelo
from calidad_suelo.preprocesado import (
    dividir_y_escalar,
    filtrar_valores_imposibles,
    preparar_matriz,
)


@pytest.fixture
def datos(df_sintetico):
    X, y = preparar_matriz(filtrar_valores_imposibles(df_sintetico))
    return dividir_y_escalar(X, y)


def test_entrenar_y_predecir_devuelve_una_prediccion_por_fila(datos):
    X_ent, X_pru, y_ent, _, _ = datos
    pred = RegresorCalidadSuelo(n_arboles=20).entrenar(X_ent, y_ent).predecir(X_pru)
    assert pred.shape == (len(X_pru),)


# PRÁCTICA EST-11 · con la misma semilla el modelo da las mismas predicciones
def test_misma_semilla_mismas_predicciones(datos):
    X_ent, X_pru, y_ent, _, _ = datos
    pred_a = RegresorCalidadSuelo(n_arboles=20, semilla=3).entrenar(X_ent, y_ent).predecir(X_pru)
    pred_b = RegresorCalidadSuelo(n_arboles=20, semilla=3).entrenar(X_ent, y_ent).predecir(X_pru)
    # n_jobs=-1 suma los árboles en paralelo: el orden de la suma varía y difiere en ~1e-14
    np.testing.assert_allclose(pred_a, pred_b, rtol=1e-12)


# PRÁCTICA EST-12 · las importancias suman 1 y están ordenadas de mayor a menor
def test_importancias_suman_uno_y_estan_ordenadas(datos):
    X_ent, _, y_ent, _, _ = datos
    importancias = RegresorCalidadSuelo(n_arboles=20).entrenar(X_ent, y_ent).importancias()
    assert importancias.sum() == pytest.approx(1.0)
    assert importancias.is_monotonic_decreasing
    assert set(importancias.index) == set(X_ent.columns)
