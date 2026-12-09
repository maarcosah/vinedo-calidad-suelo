"""Pruebas estándar de las imágenes con Pillow."""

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
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-14 · cargar_imagen devuelve una imagen RGB con el tamaño con el que se guardó
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-15 · crear_mosaico tiene tamaño (columnas·ancho, filas·alto)
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-16 · extraer_rasgos_carpeta devuelve una fila por imagen con su registro_id
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
