"""Implementación en Python de limpieza_lecturas.feature (pytest-bdd).

El .feature es el plan de pruebas en lenguaje natural; este fichero conecta cada frase con código.
"""

import numpy as np
import pandas as pd
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from calidad_suelo.preprocesado import filtrar_valores_imposibles

scenarios("features/limpieza_lecturas.feature")

COLUMNAS_FIJAS = {
    "ph": 7.0, "temperatura_suelo_c": 15.0, "conductividad_ds_m": 1.0,
    "materia_organica_pct": 2.0, "nitrogeno_mg_kg": 40.0, "radiacion_mj_m2": 15.0,
}


def _lecturas(humedades):
    return pd.DataFrame({"humedad_pct": humedades, **{k: [v] * len(humedades) for k, v in COLUMNAS_FIJAS.items()}})


@pytest.fixture
def contexto():
    """Diccionario compartido entre los pasos de un mismo escenario."""
    return {}


@given(parsers.parse("un conjunto de 4 lecturas con humedades {a:g}, {b:g}, {c:g} y {d:g}"))
def _(contexto, a, b, c, d):
    contexto["df"] = _lecturas([a, b, c, d])


@given("la primera lectura sin humedad")
def _(contexto):
    contexto["df"].loc[0, "humedad_pct"] = np.nan


@given(parsers.parse("una única lectura con humedad {humedad:g}"))
def _(contexto, humedad):
    contexto["df"] = _lecturas([humedad])


@when("filtro los valores imposibles")
def _(contexto):
    contexto["resultado"] = filtrar_valores_imposibles(contexto["df"])


@then(parsers.parse("quedan {n:d} lecturas"))
def _(contexto, n):
    assert len(contexto["resultado"]) == n


@then(parsers.parse("las humedades que quedan son {a:g} y {b:g}"))
def _(contexto, a, b):
    assert list(contexto["resultado"]["humedad_pct"]) == [a, b]
