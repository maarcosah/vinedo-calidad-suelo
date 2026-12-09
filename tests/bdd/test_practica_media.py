"""Implementación en Python de practica_media.feature (BDD-1)."""

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from calidad_suelo.metricas import media

scenarios("features/practica_media.feature")


@pytest.fixture
def contexto():
    """Diccionario compartido entre los pasos de un mismo escenario."""
    return {}


@given(parsers.parse("la lista de valores {valores}"))
def _(contexto, valores):
    contexto["valores"] = [float(v) for v in valores.split(",")]


@given("una lista vacía")
def _(contexto):
    contexto["valores"] = []


@when("calculo la media")
def _(contexto):
    # El error se guarda (no se deja escapar) para que el paso «Entonces» pueda comprobarlo
    try:
        contexto["resultado"] = media(contexto["valores"])
    except ValueError as error:
        contexto["error"] = error


@then(parsers.parse("el resultado es {esperado:g}"))
def _(contexto, esperado):
    assert "error" not in contexto
    assert contexto["resultado"] == pytest.approx(esperado)  # 0.1 + 0.2 no es exacto en coma flotante


@then(parsers.parse("se produce un ValueError que menciona «{texto}»"))
def _(contexto, texto):
    assert isinstance(contexto.get("error"), ValueError)
    assert texto in str(contexto["error"])
