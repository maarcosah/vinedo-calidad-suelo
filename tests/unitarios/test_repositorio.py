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
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-2 · filtrar_por_parcela con una parcela que no existe devuelve un DataFrame vacío
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA EST-3 · cargar desde SQLite da el mismo número de filas que el DataFrame original
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
