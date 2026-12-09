"""Pruebas con mocks (unittest.mock): sustituimos las dependencias lentas o con efectos."""

from unittest.mock import MagicMock, patch

import pandas as pd
import pytest
from PIL import Image

from calidad_suelo.datos.repositorio_sql import RepositorioSQL
from calidad_suelo.entrenar import ejecutar
from calidad_suelo.imagenes import cargar_imagen
from calidad_suelo.modelos.regresor import RegresorCalidadSuelo


# Ejemplo resuelto 1: el repositorio y los gráficos se sustituyen por dobles
def test_ejecutar_usa_el_repositorio_y_dibuja_los_graficos(df_sintetico, tmp_path):
    repositorio = MagicMock()
    repositorio.cargar.return_value = df_sintetico
    with patch("calidad_suelo.entrenar.RepositorioLecturas", return_value=repositorio) as clase, \
         patch("calidad_suelo.entrenar.grafico_real_vs_predicho") as grafico, \
         patch("calidad_suelo.entrenar.grafico_importancias") as importancias:
        resumen = ejecutar("datos_falsos.csv", tmp_path, tipo="bosque")

    clase.assert_called_once_with("datos_falsos.csv")  # se creó el repositorio con esa ruta
    repositorio.cargar.assert_called_once()  # y se cargó una sola vez
    grafico.assert_called_once()
    importancias.assert_called_once()
    assert not (tmp_path / "real_vs_predicho.png").exists()  # el gráfico real no se dibujó
    assert resumen["tipo_modelo"] == "bosque"


# Ejemplo resuelto 2: simulamos un fallo de una librería externa (Pillow)
def test_cargar_imagen_propaga_el_error_si_el_fichero_esta_corrupto(tmp_path):
    ruta = tmp_path / "rota.png"
    ruta.write_bytes(b"no soy una imagen")
    with patch("calidad_suelo.imagenes.Image.open", side_effect=OSError("fichero corrupto")):
        with pytest.raises(OSError, match="corrupto"):
            cargar_imagen(ruta)


# PRÁCTICA MOC-1 · con tipo="ridge" ejecutar NO llama a grafico_importancias
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA MOC-2 · guardar llama a joblib.dump una vez con (modelo, ruta) y no escribe en disco
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA MOC-3 · RepositorioSQL.cargar convierte la fecha usando una consulta simulada
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA MOC-4 · generar_imagen_muestra se llama una vez por fila al guardar muestras (usa wraps)
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
