"""Pruebas estándar del acceso a datos (ejemplos resueltos + prácticas)."""

import pandas as pd
import pytest

from calidad_suelo.datos.generador import guardar_dataset
from calidad_suelo.datos.repositorio import RepositorioLecturas


def test_cargar_csv_devuelve_columnas_y_fechas(csv_pequeno):
    df = RepositorioLecturas(csv_pequeno).cargar()
    assert {"parcela_id", "fecha", "indice_calidad_suelo"} <= set(df.columns)
    assert pd.api.types.is_datetime64_any_dtype(df["fecha"])


def test_ruta_inexistente_lanza_filenotfound(tmp_path):
    with pytest.raises(FileNotFoundError):
        RepositorioLecturas(tmp_path / "no_existe.csv").cargar()


def test_formato_no_soportado_lanza_valueerror(tmp_path):
    fichero = tmp_path / "datos.xlsx"
    fichero.write_text("x")
    with pytest.raises(ValueError, match="no soportado"):
        RepositorioLecturas(fichero).cargar()


# PRÁCTICA EST-1 · filtrar_por_parcela devuelve solo las filas de esa parcela
def test_filtrar_por_parcela_devuelve_solo_esa_parcela(csv_pequeno, df_sintetico):
    resultado = RepositorioLecturas(csv_pequeno).filtrar_por_parcela("P03")
    assert set(resultado["parcela_id"]) == {"P03"}
    assert len(resultado) == (df_sintetico["parcela_id"] == "P03").sum()


# PRÁCTICA EST-2 · filtrar_por_parcela con una parcela que no existe devuelve un DataFrame vacío
def test_filtrar_por_parcela_inexistente_devuelve_vacio(csv_pequeno):
    resultado = RepositorioLecturas(csv_pequeno).filtrar_por_parcela("P99")
    assert isinstance(resultado, pd.DataFrame)
    assert resultado.empty
    assert "parcela_id" in resultado.columns  # vacío, pero con las mismas columnas


# PRÁCTICA EST-3 · cargar desde SQLite da el mismo número de filas que el DataFrame original
def test_cargar_desde_sqlite_conserva_el_numero_de_filas(tmp_path, df_sintetico):
    (ruta_db,) = guardar_dataset(df_sintetico, tmp_path / "suelo", formato="sqlite")
    df = RepositorioLecturas(ruta_db).cargar()
    assert len(df) == len(df_sintetico)
    assert pd.api.types.is_datetime64_any_dtype(df["fecha"])
