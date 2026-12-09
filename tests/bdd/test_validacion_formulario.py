"""Implementación en Python de validacion_formulario.feature (pytest-bdd)."""

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from calidad_suelo.web import validar_entrada

scenarios("features/validacion_formulario.feature")

FORMULARIO_VALIDO = {
    "humedad_pct": "27", "ph": "7.0", "temperatura_suelo_c": "18", "conductividad_ds_m": "0.8",
    "materia_organica_pct": "3.0", "nitrogeno_mg_kg": "60", "radiacion_mj_m2": "15",
    "altitud_m": "300", "variedad": "Tempranillo", "orientacion": "Norte",
}


@pytest.fixture
def contexto():
    return {"formulario": dict(FORMULARIO_VALIDO)}


@given("un formulario con todos los campos válidos")
def _(contexto):
    pass  # el contexto ya parte de un formulario válido


@given(parsers.parse("un formulario con {campo} igual a {valor}"))
def _(contexto, campo, valor):
    contexto["formulario"][campo] = valor


@when("valido la entrada")
def _(contexto):
    contexto["entrada"], contexto["error"] = validar_entrada(contexto["formulario"])


@then("no hay error")
def _(contexto):
    assert contexto["error"] is None


@then(parsers.parse("el error menciona {texto}"))
def _(contexto, texto):
    assert contexto["error"] is not None
    # «deber ser un número» es una abreviatura del mensaje real; el resto son etiquetas literales
    esperado = "debe ser un número" if texto == "deber ser un número" else texto
    assert esperado in contexto["error"]
