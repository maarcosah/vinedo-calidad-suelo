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
def test_ejecutar_con_ridge_no_dibuja_importancias(df_sintetico, tmp_path):
    repositorio = MagicMock()
    repositorio.cargar.return_value = df_sintetico
    with patch("calidad_suelo.entrenar.grafico_real_vs_predicho"), \
         patch("calidad_suelo.entrenar.grafico_importancias") as importancias:
        resumen = ejecutar(None, tmp_path, tipo="ridge", repositorio=repositorio)
    importancias.assert_not_called()
    assert resumen["tipo_modelo"] == "ridge"


# PRÁCTICA MOC-2 · guardar llama a joblib.dump una vez con (modelo, ruta) y no escribe en disco
def test_guardar_llama_a_joblib_dump_sin_escribir(tmp_path):
    modelo = RegresorCalidadSuelo(tipo="ridge")
    destino = tmp_path / "modelo.joblib"
    # Se parchea donde se USA: regresor.py hace «import joblib», así que se parchea su atributo
    with patch("calidad_suelo.modelos.regresor.joblib.dump") as dump:
        devuelta = modelo.guardar(destino)
    dump.assert_called_once_with(modelo, destino)
    assert devuelta == destino
    assert not destino.exists()


# PRÁCTICA MOC-3 · RepositorioSQL.cargar convierte la fecha usando una consulta simulada
def test_repositorio_sql_cargar_convierte_la_fecha():
    falso = pd.DataFrame({"parcela_id": ["P01", "P02"], "fecha": ["2024-03-01", "2024-12-31"]})
    with patch("calidad_suelo.datos.repositorio_sql.pd.read_sql_query", return_value=falso) as consulta:
        df = RepositorioSQL("sqlite://").cargar()  # base de datos en memoria: no se toca disco
    consulta.assert_called_once()
    assert pd.api.types.is_datetime64_any_dtype(df["fecha"])
    assert df["fecha"].iloc[1] == pd.Timestamp("2024-12-31")


# PRÁCTICA MOC-4 · generar_imagen_muestra se llama una vez por fila al guardar muestras (usa wraps)
def test_guardar_muestras_genera_una_imagen_por_fila(tmp_path):
    from calidad_suelo import imagenes

    df = pd.DataFrame({"registro_id": [1, 2, 3, 4], "humedad_pct": [10, 20, 30, 40], "materia_organica_pct": [1, 2, 2, 3]})
    with patch("calidad_suelo.imagenes.generar_imagen_muestra", wraps=imagenes.generar_imagen_muestra) as espia:
        rutas = imagenes.guardar_muestras(df, tmp_path, tamano=(8, 8))
    assert espia.call_count == 4
    assert espia.call_args.kwargs["semilla"] == 4  # la última fila usa su registro_id como semilla
    assert all(r.exists() for r in rutas)  # wraps deja pasar la llamada real: las imágenes existen
