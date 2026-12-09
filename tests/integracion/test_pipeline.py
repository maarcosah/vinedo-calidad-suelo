"""Pruebas de integración con fixtures de pytest: varias piezas reales trabajando juntas."""

import json

import pytest

from calidad_suelo.datos.generador import generar_dataset
from calidad_suelo.datos.repositorio_sql import RepositorioSQL
from calidad_suelo.entrenar import ejecutar
from calidad_suelo.imagenes import cargar_imagen
from calidad_suelo.modelos.regresor import RegresorCalidadSuelo


# Ejemplo resuelto 1: lectura (CSV) + limpieza + modelo + ficheros de resultados
def test_pipeline_completo_genera_resultados(csv_pequeno, tmp_path):
    resumen = ejecutar(csv_pequeno, tmp_path / "res")
    assert resumen["metricas"]["r2"] > 0.5
    for fichero in ("modelo.joblib", "metricas.json", "real_vs_predicho.png", "importancias.png"):
        assert (tmp_path / "res" / fichero).exists()


# Ejemplo resuelto 2: encadenar fixtures (datos -> base de datos -> repositorio) y usar otro origen
@pytest.fixture
def repositorio_sql(tmp_path, df_sintetico):
    repositorio = RepositorioSQL(f"sqlite:///{tmp_path / 'lecturas.db'}")
    repositorio.guardar(df_sintetico)
    yield repositorio
    repositorio.cerrar()  # limpieza que se ejecuta al terminar la prueba


def test_pipeline_desde_base_de_datos(repositorio_sql, tmp_path):
    resumen = ejecutar(None, tmp_path / "res", repositorio=repositorio_sql)
    assert resumen["metricas"]["r2"] > 0.5


# PRÁCTICA INT-1 · el pipeline no falla con un dataset límite de solo 30 filas (hay parcelas sin filas de prueba)
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA INT-2 · fixture de módulo que ejecuta el pipeline una vez y tres pruebas que revisan sus ficheros
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
