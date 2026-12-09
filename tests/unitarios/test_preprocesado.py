"""Pruebas estándar de limpieza, codificación y partición."""

import numpy as np
import pandas as pd

from calidad_suelo.preprocesado import (
    dividir_y_escalar,
    filtrar_valores_imposibles,
    preparar_matriz,
)


def test_filtrar_elimina_humedad_fuera_de_rango(df_manual):
    resultado = filtrar_valores_imposibles(df_manual)
    assert list(resultado["humedad_pct"]) == [20.0, 30.0]


def test_dividir_no_fuga_de_datos(df_sintetico):
    X, y = preparar_matriz(filtrar_valores_imposibles(df_sintetico))
    X_ent, _, _, _, _ = dividir_y_escalar(X, y)
    # Si el escalador solo ve el entrenamiento, el entrenamiento escalado tiene media 0
    assert np.allclose(X_ent.mean(), 0.0, atol=1e-9)


# PRÁCTICA EST-4 · filtrar_valores_imposibles conserva los nulos
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-5 · preparar_matriz devuelve X e y con el mismo índice y sin nulos
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-6 · preparar_matriz codifica variedad y orientacion como columnas numéricas
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-7 · dividir_y_escalar respeta la proporción de prueba pedida
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
