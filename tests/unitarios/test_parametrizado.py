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
@pytest.mark.parametrize(
    "indice, esperada",
    [(69.99, "baja"), (70, "media"), (79.99, "media"), (80, "alta")],
    ids=["justo_bajo_70", "limite_70", "justo_bajo_80", "limite_80"],
)
def test_categoria_en_los_limites(indice, esperada):
    assert categoria(indice) == esperada


# PRÁCTICA PAR-2 · redimensionar con varios tamaños devuelve siempre el tamaño pedido
@pytest.mark.parametrize(
    "tamano",
    [(1, 1), (64, 64), (100, 20), (7, 300)],
    ids=["minimo", "cuadrado", "apaisado", "vertical"],
)
def test_redimensionar_devuelve_el_tamano_pedido(tamano):
    original = Image.new("RGB", (32, 32))
    assert redimensionar(original, tamano).size == tamano
    assert original.size == (32, 32)  # la original no cambia


# PRÁCTICA PAR-3 · guardar_dataset escribe 1, 1 y 2 ficheros según el formato csv, sqlite o ambos
@pytest.mark.parametrize(
    "formato, extensiones",
    [("csv", {".csv"}), ("sqlite", {".db"}), ("ambos", {".csv", ".db"})],
    ids=["csv", "sqlite", "ambos"],
)
def test_guardar_dataset_escribe_segun_el_formato(tmp_path, formato, extensiones):
    rutas = guardar_dataset(generar_dataset(20), tmp_path / "suelo", formato=formato)
    assert len(rutas) == len(extensiones)
    assert {r.suffix for r in rutas} == extensiones
    assert all(r.exists() for r in rutas)


# PRÁCTICA PAR-4 · evaluar: el MAE de varios pares (real, predicho) conocidos
@pytest.mark.parametrize(
    "real, predicho, mae",
    [
        pytest.param([10, 20], [10, 20], 0.0, id="perfecta"),
        pytest.param([10, 20], [12, 18], 2.0, id="error_simetrico"),
        pytest.param([0, 0, 0, 0], [1, 2, 3, 4], 2.5, id="siempre_por_encima"),
        pytest.param([50.5, 60.25], [50, 60], 0.375, id="decimales"),
    ],
)
def test_evaluar_mae_conocido(real, predicho, mae):
    assert evaluar(real, predicho)["mae"] == pytest.approx(mae)
