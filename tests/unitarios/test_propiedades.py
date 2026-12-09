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
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA PRO-2 · filtrar_valores_imposibles es idempotente: filtrar dos veces = filtrar una
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA PRO-3 · categoria devuelve siempre una de tres etiquetas y nunca baja al subir el índice
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA PRO-4 · el filtrado nunca devuelve más filas de las que recibe
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
