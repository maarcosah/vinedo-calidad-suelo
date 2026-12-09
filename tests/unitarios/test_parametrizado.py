"""Pruebas parametrizadas: un mismo test con muchos casos (@pytest.mark.parametrize)."""

import pytest
from PIL import Image

from calidad_suelo.datos.generador import generar_dataset, guardar_dataset
from calidad_suelo.imagenes import redimensionar
from calidad_suelo.metricas import evaluar, media
from calidad_suelo.preprocesado import filtrar_valores_imposibles
from calidad_suelo.web import categoria


# Ejemplo resuelto 1: varios casos de `media`, con un nombre legible para cada uno
@pytest.mark.parametrize(
    "valores, esperado",
    [
        pytest.param([7, 8, 9], 8.0, id="normal"),
        pytest.param([10], 10.0, id="un_solo_valor"),
        pytest.param([1, 2], 1.5, id="resultado_decimal"),
        pytest.param([-5, 5], 0.0, id="negativos"),
    ],
)
def test_media_parametrizada(valores, esperado):
    assert media(valores) == esperado


# Ejemplo resuelto 2: los valores justo en la frontera de un rango válido
@pytest.mark.parametrize(
    "humedad, se_conserva",
    [(-0.01, False), (0, True), (100, True), (100.01, False)],
    ids=["justo_bajo_cero", "limite_inferior", "limite_superior", "justo_sobre_100"],
)
def test_filtrar_humedad_en_los_limites(df_manual, humedad, se_conserva):
    df = df_manual.iloc[[0]].copy()
    df["humedad_pct"] = humedad
    assert (len(filtrar_valores_imposibles(df)) == 1) is se_conserva


# PRÁCTICA PAR-1 · categoria en los límites 69.99, 70, 79.99 y 80
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA PAR-2 · redimensionar con varios tamaños devuelve siempre el tamaño pedido
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA PAR-3 · guardar_dataset escribe 1, 1 y 2 ficheros según el formato csv, sqlite o ambos
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA PAR-4 · evaluar: el MAE de varios pares (real, predicho) conocidos
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
