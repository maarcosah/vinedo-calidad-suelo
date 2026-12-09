"""Integración con una base de datos real en un contenedor (Testcontainers).

El mismo test se ejecuta con SQLite (siempre) y con PostgreSQL dentro de un contenedor
Docker (solo si Docker está disponible; si no, esa variante se salta sola).
"""

import pandas as pd
import pytest
from sqlalchemy import create_engine, text

from calidad_suelo.datos.repositorio_sql import RepositorioSQL
from calidad_suelo.entrenar import ejecutar


def _docker_disponible() -> bool:
    try:
        import docker

        cliente = docker.from_env()
        try:
            cliente.ping()
        finally:
            cliente.close()
        return True
    except Exception:
        return False


@pytest.fixture(scope="session")
def url_postgres():
    """Arranca UN contenedor de PostgreSQL para toda la sesión y lo destruye al terminar."""
    pytest.importorskip("testcontainers")
    try:
        from testcontainers.community.postgres import PostgresContainer
    except ImportError:  # versiones anteriores de testcontainers
        from testcontainers.postgres import PostgresContainer
    with PostgresContainer("postgres:16-alpine") as contenedor:
        yield contenedor.get_connection_url()


@pytest.fixture(
    params=[
        "sqlite",
        pytest.param(
            "postgres",
            marks=[pytest.mark.docker, pytest.mark.skipif(not _docker_disponible(), reason="Docker no está disponible")],
        ),
    ]
)
def url_bd(request, tmp_path):
    """URL de la base de datos: SQLite en un fichero temporal o PostgreSQL en un contenedor."""
    if request.param == "sqlite":
        return f"sqlite:///{tmp_path / 'lecturas.db'}"
    return request.getfixturevalue("url_postgres")


# Ejemplo resuelto 1: ida y vuelta de los datos por la base de datos
def test_guardar_y_cargar_conserva_los_datos(url_bd, df_sintetico):
    repositorio = RepositorioSQL(url_bd)
    assert repositorio.guardar(df_sintetico) == len(df_sintetico)
    cargado = repositorio.cargar()
    assert pd.api.types.is_datetime64_any_dtype(cargado["fecha"])
    pd.testing.assert_frame_equal(
        cargado.drop(columns="fecha"), df_sintetico.drop(columns="fecha"), check_dtype=False
    )
    repositorio.cerrar()


# Ejemplo resuelto 2: una consulta parametrizada contra la base de datos real
def test_filtrar_por_parcela_equivale_a_filtrar_en_pandas(url_bd, df_sintetico):
    repositorio = RepositorioSQL(url_bd)
    repositorio.guardar(df_sintetico)
    desde_bd = repositorio.filtrar_por_parcela("P03")
    esperado = df_sintetico[df_sintetico["parcela_id"] == "P03"]
    assert sorted(desde_bd["registro_id"]) == sorted(esperado["registro_id"])
    repositorio.cerrar()


# PRÁCTICA TC-1 · el pipeline completo funciona leyendo desde la base de datos (SQLite y PostgreSQL)
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA TC-2 · fixture de módulo que carga los datos y prueba un COUNT(*) y los nulos con SQL directo
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
