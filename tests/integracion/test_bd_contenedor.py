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
def test_pipeline_completo_desde_la_base_de_datos(url_bd, df_sintetico, tmp_path):
    repositorio = RepositorioSQL(url_bd)
    repositorio.guardar(df_sintetico)
    try:
        resumen = ejecutar(None, tmp_path / "res", repositorio=repositorio)
    finally:
        repositorio.cerrar()
    assert resumen["metricas"]["r2"] > 0.5
    assert (tmp_path / "res" / "metricas.json").exists()


# PRÁCTICA TC-2 · fixture de módulo que carga los datos y prueba un COUNT(*) y los nulos con SQL directo
@pytest.fixture(
    scope="module",
    params=[
        "sqlite",
        pytest.param(
            "postgres",
            marks=[pytest.mark.docker, pytest.mark.skipif(not _docker_disponible(), reason="Docker no está disponible")],
        ),
    ],
)
def bd_cargada(request, tmp_path_factory, df_sintetico):
    """Carga las lecturas UNA vez por módulo (y por motor) y devuelve un motor SQLAlchemy."""
    if request.param == "sqlite":
        url = f"sqlite:///{tmp_path_factory.mktemp('tc2') / 'lecturas.db'}"
    else:
        url = request.getfixturevalue("url_postgres")
    RepositorioSQL(url).guardar(df_sintetico)
    motor = create_engine(url)
    yield motor
    motor.dispose()


def test_count_coincide_con_el_dataframe(bd_cargada, df_sintetico):
    with bd_cargada.connect() as conexion:
        total = conexion.execute(text("SELECT COUNT(*) FROM lecturas")).scalar_one()
    assert total == len(df_sintetico)


def test_los_nulos_se_conservan_en_la_base_de_datos(bd_cargada, df_sintetico):
    with bd_cargada.connect() as conexion:
        nulos = conexion.execute(text("SELECT COUNT(*) FROM lecturas WHERE humedad_pct IS NULL")).scalar_one()
    assert nulos == df_sintetico["humedad_pct"].isna().sum() > 0
