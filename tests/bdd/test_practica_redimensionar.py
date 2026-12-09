"""Implementación en Python de practica_redimensionar.feature (BDD-2)."""

import pytest
from PIL import Image
from pytest_bdd import given, parsers, scenarios, then, when

from calidad_suelo.imagenes import redimensionar

scenarios("features/practica_redimensionar.feature")


@pytest.fixture
def contexto():
    """Diccionario compartido entre los pasos de un mismo escenario."""
    return {}


@given(parsers.parse("una foto de {ancho:d} por {alto:d} píxeles"))
def _(contexto, ancho, alto):
    contexto["foto"] = Image.new("RGB", (ancho, alto), (120, 90, 60))


@when(parsers.parse("la redimensiono a {ancho:d} por {alto:d}"))
def _(contexto, ancho, alto):
    try:
        contexto["copia"] = redimensionar(contexto["foto"], (ancho, alto))
    except ValueError as error:
        contexto["error"] = error


@then(parsers.parse("la copia mide {ancho:d} por {alto:d}"))
def _(contexto, ancho, alto):
    assert contexto["copia"].size == (ancho, alto)


@then(parsers.parse("la foto original sigue midiendo {ancho:d} por {alto:d}"))
def _(contexto, ancho, alto):
    assert contexto["foto"].size == (ancho, alto)


@then(parsers.parse("se produce un ValueError que menciona «{texto}»"))
def _(contexto, texto):
    assert isinstance(contexto.get("error"), ValueError)
    assert texto in str(contexto["error"])
