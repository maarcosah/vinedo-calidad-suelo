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
def test_pipeline_con_dataset_limite_de_30_filas(tmp_path):
    csv = tmp_path / "pequeno.csv"
    generar_dataset(30, semilla=42).to_csv(csv, index=False)
    resumen = ejecutar(csv, tmp_path / "res")
    assert resumen["filas_prueba"] >= 1
    # Con tan pocas filas, alguna parcela no tiene filas de prueba: su error es None en el JSON
    assert None in resumen["mae_por_parcela"].values()
    guardado = json.loads((tmp_path / "res" / "metricas.json").read_text(encoding="utf-8"))
    assert guardado["mae_por_parcela"] == resumen["mae_por_parcela"]


# PRÁCTICA INT-2 · fixture de módulo que ejecuta el pipeline una vez y tres pruebas que revisan sus ficheros
@pytest.fixture(scope="module")
def resultados_pipeline(tmp_path_factory):
    """Ejecuta el pipeline UNA sola vez para las tres pruebas siguientes (scope="module")."""
    carpeta = tmp_path_factory.mktemp("pipeline")
    csv = carpeta / "suelo.csv"
    generar_dataset(400, semilla=11).to_csv(csv, index=False)
    resumen = ejecutar(csv, carpeta / "res")
    return carpeta / "res", resumen


def test_metricas_json_coincide_con_el_resumen(resultados_pipeline):
    carpeta, resumen = resultados_pipeline
    guardado = json.loads((carpeta / "metricas.json").read_text(encoding="utf-8"))
    assert guardado["metricas"] == resumen["metricas"]
    assert set(guardado["metricas"]) == {"mae", "rmse", "r2"}


def test_el_modelo_guardado_se_puede_cargar_y_esta_entrenado(resultados_pipeline):
    carpeta, _ = resultados_pipeline
    modelo = RegresorCalidadSuelo.cargar(carpeta / "modelo.joblib")
    assert modelo.entrenado
    assert modelo.tipo == "bosque"


def test_los_graficos_son_imagenes_validas(resultados_pipeline):
    carpeta, _ = resultados_pipeline
    for nombre in ("real_vs_predicho.png", "importancias.png"):
        imagen = cargar_imagen(carpeta / nombre)
        assert imagen.width > 100 and imagen.height > 100
