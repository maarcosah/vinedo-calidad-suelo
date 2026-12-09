"""Pruebas estándar de las imágenes con Pillow."""

import pandas as pd
from PIL import Image

from calidad_suelo.imagenes import (
    cargar_imagen,
    crear_mosaico,
    extraer_rasgos_carpeta,
    generar_imagen_muestra,
    guardar_muestras,
    rasgos_imagen,
)


def test_generar_imagen_muestra_tiene_el_tamano_y_modo_pedidos():
    imagen = generar_imagen_muestra(25, 2.0, tamano=(32, 16))
    assert imagen.size == (32, 16)
    assert imagen.mode == "RGB"


def test_suelo_humedo_es_mas_oscuro_que_suelo_seco():
    seco = rasgos_imagen(generar_imagen_muestra(5, 0.5, semilla=1))
    humedo = rasgos_imagen(generar_imagen_muestra(40, 3.0, semilla=1))
    assert humedo["brillo"] < seco["brillo"]


def test_rasgos_de_un_color_solido():
    rasgos = rasgos_imagen(Image.new("RGB", (4, 4), (100, 150, 200)))
    assert rasgos == {"r_medio": 100.0, "g_medio": 150.0, "b_medio": 200.0, "brillo": 140.75}


# PRÁCTICA EST-13 · guardar_muestras crea un fichero por cada fila
def test_guardar_muestras_crea_un_fichero_por_fila(tmp_path):
    df = pd.DataFrame({"registro_id": [1, 2, 3], "humedad_pct": [10, 25, 40], "materia_organica_pct": [1, 2, 3]})
    rutas = guardar_muestras(df, tmp_path / "img", tamano=(8, 8))
    assert len(rutas) == 3
    assert all(r.exists() for r in rutas)
    assert [r.name for r in rutas] == ["muestra_00001.png", "muestra_00002.png", "muestra_00003.png"]


# PRÁCTICA EST-14 · cargar_imagen devuelve una imagen RGB con el tamaño con el que se guardó
def test_cargar_imagen_devuelve_rgb_con_su_tamano(tmp_path):
    ruta = tmp_path / "gris.png"
    Image.new("L", (12, 7), 128).save(ruta)  # se guarda en escala de grises
    imagen = cargar_imagen(ruta)
    assert imagen.mode == "RGB"
    assert imagen.size == (12, 7)


# PRÁCTICA EST-15 · crear_mosaico tiene tamaño (columnas·ancho, filas·alto)
def test_crear_mosaico_tiene_el_tamano_esperado(tmp_path):
    rutas = []
    for i in range(5):
        ruta = tmp_path / f"c{i}.png"
        Image.new("RGB", (20, 20), (i * 40, 0, 0)).save(ruta)
        rutas.append(ruta)
    mosaico = crear_mosaico(rutas, columnas=2, tamano=(10, 8))
    assert mosaico.size == (2 * 10, 3 * 8)  # 5 imágenes en 2 columnas -> 3 filas


# PRÁCTICA EST-16 · extraer_rasgos_carpeta devuelve una fila por imagen con su registro_id
def test_extraer_rasgos_carpeta_una_fila_por_imagen(tmp_path):
    df = pd.DataFrame({"registro_id": [7, 42], "humedad_pct": [10, 40], "materia_organica_pct": [1, 3]})
    guardar_muestras(df, tmp_path, tamano=(8, 8))
    rasgos = extraer_rasgos_carpeta(tmp_path)
    assert list(rasgos["registro_id"]) == [7, 42]
    assert {"r_medio", "g_medio", "b_medio", "brillo"} <= set(rasgos.columns)
