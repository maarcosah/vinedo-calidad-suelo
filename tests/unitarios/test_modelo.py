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
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-12 · las importancias suman 1 y están ordenadas de mayor a menor
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
