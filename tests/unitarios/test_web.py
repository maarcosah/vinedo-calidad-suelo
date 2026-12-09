"""Pruebas funcionales de la aplicación web con el cliente de pruebas de Flask (sin navegador)."""

import pytest

from calidad_suelo.web import categoria, crear_app, entrenar_componentes, validar_entrada

BUENA = {
    "humedad_pct": "27", "ph": "7.0", "temperatura_suelo_c": "18", "conductividad_ds_m": "0.8",
    "materia_organica_pct": "3.0", "nitrogeno_mg_kg": "60", "radiacion_mj_m2": "15",
    "altitud_m": "300", "variedad": "Tempranillo", "orientacion": "Norte",
}


@pytest.fixture(scope="module")
def cliente():
    return crear_app(entrenar_componentes(n_registros=500)).test_client()


def test_salud_devuelve_ok(cliente):
    r = cliente.get("/salud")
    assert r.status_code == 200
    assert r.get_json()["estado"] == "ok"


def test_validar_entrada_correcta():
    entrada, error = validar_entrada(BUENA)
    assert error is None
    assert entrada["ph"] == 7.0


def test_validar_entrada_con_ph_fuera_de_rango():
    entrada, error = validar_entrada({**BUENA, "ph": "20"})
    assert entrada == {}
    assert "pH" in error


def test_api_devuelve_un_indice_entre_0_y_100(cliente):
    r = cliente.post("/api/predecir", json=BUENA)
    assert r.status_code == 200
    assert 0 <= r.get_json()["indice"] <= 100


def test_formulario_con_error_devuelve_400_y_mensaje(cliente):
    r = cliente.post("/predecir", data={**BUENA, "ph": "abc"})
    assert r.status_code == 400
    assert 'data-testid="error"' in r.get_data(as_text=True)


def test_categoria_cubre_las_tres_etiquetas():
    assert [categoria(x) for x in (50, 75, 90)] == ["baja", "media", "alta"]
