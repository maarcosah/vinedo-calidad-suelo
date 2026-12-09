"""Implementación en Python de practica_filtrar_parcela.feature (BDD-3)."""

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from calidad_suelo.datos.generador import generar_dataset
from calidad_suelo.datos.repositorio import RepositorioLecturas

scenarios("features/practica_filtrar_parcela.feature")


@pytest.fixture
def contexto():
    """Diccionario compartido entre los pasos de un mismo escenario."""
    return {}


@given(parsers.parse("un fichero CSV con {a:d} lecturas de P01, {b:d} de P02 y {c:d} de P03"))
def _(contexto, tmp_path, a, b, c):
    df = generar_dataset(a + b + c, n_parcelas=1)
    df["parcela_id"] = ["P01"] * a + ["P02"] * b + ["P03"] * c
    ruta = tmp_path / "lecturas.csv"
    df.to_csv(ruta, index=False)
    contexto["repositorio"] = RepositorioLecturas(ruta)
    contexto["columnas"] = list(df.columns)


@when(parsers.parse("consulto la parcela {parcela}"))
def _(contexto, parcela):
    contexto["resultado"] = contexto["repositorio"].filtrar_por_parcela(parcela)


@then(parsers.parse("obtengo {n:d} lecturas"))
def _(contexto, n):
    assert len(contexto["resultado"]) == n


@then(parsers.parse("todas son de la parcela {parcela}"))
def _(contexto, parcela):
    assert set(contexto["resultado"]["parcela_id"]) == {parcela}


@then("obtengo un resultado vacío con las mismas columnas")
def _(contexto):
    assert contexto["resultado"].empty
    assert list(contexto["resultado"].columns) == contexto["columnas"]
