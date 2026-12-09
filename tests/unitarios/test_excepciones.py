"""Pruebas de excepciones: comprobamos que los errores se lanzan, con el tipo y el mensaje correctos."""

import pytest
from PIL import Image

from calidad_suelo.datos.generador import generar_dataset
from calidad_suelo.datos.repositorio_sql import RepositorioSQL
from calidad_suelo.imagenes import cargar_imagen, guardar_muestras, redimensionar
from calidad_suelo.modelos.regresor import RegresorCalidadSuelo
from calidad_suelo.preprocesado import dividir_y_escalar, preparar_matriz


# Ejemplo resuelto 1: tipo de excepción + fragmento del mensaje (match)
def test_tipo_de_modelo_no_soportado_lanza_valueerror():
    with pytest.raises(ValueError, match="no soportado"):
        RegresorCalidadSuelo(tipo="red_neuronal")


# Ejemplo resuelto 2: inspeccionar la excepción capturada
def test_redimensionar_tamano_no_positivo_lanza_valueerror():
    with pytest.raises(ValueError) as info:
        redimensionar(Image.new("RGB", (4, 4)), (0, 5))
    assert "positivos" in str(info.value)


# Ejemplo resuelto 3: excepción de la librería estándar
def test_cargar_imagen_inexistente_lanza_filenotfound(tmp_path):
    with pytest.raises(FileNotFoundError, match="No existe la imagen"):
        cargar_imagen(tmp_path / "nada.png")


# PRÁCTICA EXC-1 · RepositorioSQL rechaza un nombre de tabla peligroso con ValueError
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EXC-2 · generar_dataset lanza ValueError con 0 registros y con pct_nulos fuera de [0, 1)
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EXC-3 · guardar_muestras lanza ValueError si el formato de imagen no es válido
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EXC-4 · predecir sin entrenar lanza RuntimeError
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EXC-5 · dividir_y_escalar lanza ValueError si test_size está fuera de (0, 1)
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EXC-6 · preparar_matriz lanza KeyError si falta una columna necesaria
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
