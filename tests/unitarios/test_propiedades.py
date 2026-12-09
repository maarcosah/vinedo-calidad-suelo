"""Pruebas por propiedades (Hypothesis): describimos reglas que se cumplen para CUALQUIER entrada."""

from hypothesis import given, settings
from hypothesis import strategies as st
from PIL import Image

from calidad_suelo.datos.generador import generar_dataset
from calidad_suelo.imagenes import redimensionar
from calidad_suelo.metricas import evaluar, media
from calidad_suelo.preprocesado import filtrar_valores_imposibles
from calidad_suelo.web import categoria

numeros = st.floats(min_value=-1e6, max_value=1e6, allow_nan=False, allow_infinity=False)


# Ejemplo resuelto 1: la media siempre está entre el mínimo y el máximo
@given(st.lists(numeros, min_size=1, max_size=50))
def test_la_media_esta_entre_el_minimo_y_el_maximo(valores):
    assert min(valores) - 1e-6 <= media(valores) <= max(valores) + 1e-6


# Ejemplo resuelto 2: redimensionar siempre devuelve el tamaño pedido, sea cual sea
@given(st.integers(min_value=1, max_value=64), st.integers(min_value=1, max_value=64))
def test_redimensionar_siempre_devuelve_el_tamano_pedido(ancho, alto):
    assert redimensionar(Image.new("RGB", (8, 8)), (ancho, alto)).size == (ancho, alto)


# PRÁCTICA PRO-1 · evaluar(y, y) siempre da MAE 0 y RMSE 0, para cualquier lista
@given(st.lists(numeros, min_size=2, max_size=50))
def test_evaluar_y_consigo_misma_da_error_cero(valores):
    metricas = evaluar(valores, valores)
    assert metricas["mae"] == 0
    assert metricas["rmse"] == 0


# PRÁCTICA PRO-2 · filtrar_valores_imposibles es idempotente: filtrar dos veces = filtrar una
@settings(max_examples=15)
@given(st.integers(min_value=0, max_value=10_000))
def test_filtrar_es_idempotente(semilla):
    df = generar_dataset(60, semilla=semilla, pct_atipicos=0.2, pct_nulos=0.1)
    una_vez = filtrar_valores_imposibles(df)
    dos_veces = filtrar_valores_imposibles(una_vez)
    assert dos_veces.equals(una_vez)


# PRÁCTICA PRO-3 · categoria devuelve siempre una de tres etiquetas y nunca baja al subir el índice
@given(numeros, numeros)
def test_categoria_valida_y_monotona(a, b):
    orden = {"baja": 0, "media": 1, "alta": 2}
    bajo, alto = sorted((a, b))
    assert categoria(a) in orden
    assert orden[categoria(bajo)] <= orden[categoria(alto)]


# PRÁCTICA PRO-4 · el filtrado nunca devuelve más filas de las que recibe
@given(st.lists(st.one_of(numeros, st.just(float("nan"))), min_size=1, max_size=40))
def test_filtrar_nunca_devuelve_mas_filas(humedades):
    n = len(humedades)
    df = generar_dataset(n, pct_nulos=0, pct_atipicos=0).assign(humedad_pct=humedades)
    assert len(filtrar_valores_imposibles(df)) <= n
