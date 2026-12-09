"""Pruebas de excepciones: comprobamos que los errores se lanzan, con el tipo y el mensaje correctos."""

import pytest
from PIL import Image

from calidad_suelo.datos.generador import generar_dataset
from calidad_suelo.datos.repositorio_sql import RepositorioSQL
from calidad_suelo.imagenes import (
    cargar_imagen,
    crear_mosaico,
    generar_imagen_muestra,
    guardar_muestras,
    redimensionar,
)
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
def test_repositorio_sql_rechaza_tabla_peligrosa():
    with pytest.raises(ValueError, match="no válido"):
        RepositorioSQL("sqlite://", tabla="lecturas; DROP TABLE lecturas")


# PRÁCTICA EXC-2 · generar_dataset lanza ValueError con 0 registros y con pct_nulos fuera de [0, 1)
@pytest.mark.parametrize(
    "parametros",
    [{"n_registros": 0}, {"pct_nulos": 1.0}, {"pct_nulos": -0.1}],
    ids=["cero_registros", "pct_nulos_1", "pct_nulos_negativo"],
)
def test_generar_dataset_rechaza_parametros_fuera_de_rango(parametros):
    with pytest.raises(ValueError):
        generar_dataset(**parametros)


# PRÁCTICA EXC-3 · guardar_muestras lanza ValueError si el formato de imagen no es válido
def test_guardar_muestras_formato_no_valido(tmp_path, df_sintetico):
    with pytest.raises(ValueError, match="no válido"):
        guardar_muestras(df_sintetico.head(2), tmp_path, formato="gif")
    assert not any(tmp_path.iterdir())  # se valida antes de escribir nada


# PRÁCTICA EXC-4 · predecir sin entrenar lanza RuntimeError
def test_predecir_sin_entrenar_lanza_runtimeerror():
    with pytest.raises(RuntimeError, match="no está entrenado"):
        RegresorCalidadSuelo(tipo="ridge").predecir([[0.0]])


# PRÁCTICA EXC-5 · dividir_y_escalar lanza ValueError si test_size está fuera de (0, 1)
@pytest.mark.parametrize("test_size", [0, 1, -0.2, 1.5])
def test_dividir_rechaza_test_size_fuera_de_rango(df_sintetico, test_size):
    X, y = preparar_matriz(df_sintetico)
    with pytest.raises(ValueError, match="test_size"):
        dividir_y_escalar(X, y, test_size=test_size)


# PRÁCTICA EXC-6 · preparar_matriz lanza KeyError si falta una columna necesaria
def test_preparar_matriz_sin_columna_lanza_keyerror(df_sintetico):
    with pytest.raises(KeyError, match="ph"):
        preparar_matriz(df_sintetico.drop(columns="ph"))


# v0.1.1 · Regresión del defecto 9: generar_imagen_muestra aceptaba tamaños no positivos
@pytest.mark.parametrize("tamano", [(0, 5), (5, 0), (-3, 4)], ids=["ancho_cero", "alto_cero", "ancho_negativo"])
def test_generar_imagen_muestra_tamano_no_positivo_lanza_valueerror(tamano):
    with pytest.raises(ValueError, match="positivos"):
        generar_imagen_muestra(20, 2.0, tamano=tamano)


# Huecos detectados con el informe de cobertura (líneas en rojo de imagenes.py y regresor.py)
@pytest.mark.parametrize(
    "rutas, columnas, mensaje",
    [([], 4, "No hay imágenes"), (["a.png"], 0, "columnas")],
    ids=["sin_imagenes", "cero_columnas"],
)
def test_crear_mosaico_rechaza_entradas_no_validas(rutas, columnas, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        crear_mosaico(rutas, columnas=columnas)


def test_importancias_solo_con_bosque_entrenado():
    with pytest.raises(ValueError, match="Solo el bosque"):
        RegresorCalidadSuelo(tipo="ridge").importancias()
    with pytest.raises(RuntimeError, match="no está entrenado"):
        RegresorCalidadSuelo(tipo="bosque").importancias()
