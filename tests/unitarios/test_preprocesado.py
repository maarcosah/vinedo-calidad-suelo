"""Pruebas estándar de limpieza, codificación y partición."""

import numpy as np
import pytest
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
def test_filtrar_conserva_los_nulos(df_manual):
    df = df_manual.copy()
    df.loc[0, "humedad_pct"] = np.nan
    resultado = filtrar_valores_imposibles(df)
    assert len(resultado) == 2  # el nulo (fila 0) y el 30 se quedan; -1 y 105 se van
    assert resultado["humedad_pct"].isna().sum() == 1
    assert len(df) == 4  # el original no se modifica


# PRÁCTICA EST-5 · preparar_matriz devuelve X e y con el mismo índice y sin nulos
def test_preparar_matriz_mismo_indice_y_sin_nulos(df_sintetico):
    X, y = preparar_matriz(filtrar_valores_imposibles(df_sintetico))
    assert X.index.equals(y.index)
    assert not X.isna().any().any()
    assert not y.isna().any()


# PRÁCTICA EST-6 · preparar_matriz codifica variedad y orientacion como columnas numéricas
def test_preparar_matriz_codifica_las_categorias(df_sintetico):
    X, _ = preparar_matriz(filtrar_valores_imposibles(df_sintetico))
    assert "variedad" not in X.columns and "orientacion" not in X.columns
    assert any(c.startswith("variedad_") for c in X.columns)
    assert any(c.startswith("orientacion_") for c in X.columns)
    assert all(pd.api.types.is_numeric_dtype(X[c]) for c in X.columns)


# PRÁCTICA EST-7 · dividir_y_escalar respeta la proporción de prueba pedida
def test_dividir_respeta_la_proporcion_de_prueba(df_sintetico):
    X, y = preparar_matriz(filtrar_valores_imposibles(df_sintetico))
    X_ent, X_pru, y_ent, y_pru, _ = dividir_y_escalar(X, y, test_size=0.25)
    assert len(X_pru) == pytest.approx(0.25 * len(X), abs=1)
    assert len(X_ent) + len(X_pru) == len(X)
    assert len(y_ent) == len(X_ent) and len(y_pru) == len(X_pru)
