"""Pruebas de extremo a extremo (E2E) con Playwright: un navegador real usa la aplicación.

Preparación (una sola vez):   playwright install chromium
Ejecución:                    pytest -m e2e --browser chromium
Ver el navegador:             pytest -m e2e --headed --slowmo 400
Evidencias para el informe:   pytest -m e2e --tracing on --video on --screenshot on --output informes/playwright
"""

import pytest

pytest.importorskip("playwright")
from playwright.sync_api import Page, expect  # noqa: E402

pytestmark = pytest.mark.e2e

SUELO_BUENO = {
    "Humedad (%)": "27", "pH": "7.0", "Temperatura del suelo (°C)": "18",
    "Conductividad (dS/m)": "0.8", "Materia orgánica (%)": "3.0",
    "Nitrógeno (mg/kg)": "60", "Radiación (MJ/m²)": "15", "Altitud (m)": "300",
}
SUELO_MALO = {
    "Humedad (%)": "8", "pH": "5.0", "Temperatura del suelo (°C)": "38",
    "Conductividad (dS/m)": "3.5", "Materia orgánica (%)": "0.5",
    "Nitrógeno (mg/kg)": "10", "Radiación (MJ/m²)": "15", "Altitud (m)": "300",
}


def rellenar_y_enviar(page: Page, valores: dict, variedad: str = "Tempranillo", orientacion: str = "Norte"):
    """Rellena el formulario como lo haría una persona y pulsa el botón."""
    for etiqueta, valor in valores.items():
        page.get_by_label(etiqueta, exact=True).fill(valor)
    page.get_by_label("Variedad").select_option(variedad)
    page.get_by_label("Orientación").select_option(orientacion)
    page.get_by_role("button", name="Estimar calidad").click()


# Ejemplo resuelto 1: el camino feliz
def test_un_suelo_bueno_da_calidad_alta(page: Page):
    page.goto("/")
    expect(page).to_have_title("Calidad del suelo en viñedos")
    rellenar_y_enviar(page, SUELO_BUENO)
    expect(page.get_by_test_id("resultado")).to_contain_text("Índice de calidad estimado")
    expect(page.get_by_test_id("categoria")).to_have_text("Calidad alta")


# Ejemplo resuelto 2: un dato inválido muestra un error y no hay resultado
def test_un_ph_fuera_de_rango_muestra_un_error(page: Page):
    page.goto("/")
    rellenar_y_enviar(page, {**SUELO_BUENO, "pH": "20"})
    expect(page.get_by_test_id("error")).to_contain_text("pH")
    expect(page.get_by_test_id("resultado")).to_have_count(0)


# PRÁCTICA E2E-1 · un suelo claramente malo da «Calidad baja»
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA E2E-2 · tras enviar, el formulario conserva la variedad y la orientación elegidas
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA E2E-3 · un texto en un campo numérico muestra el error «debe ser un número»
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)


# PRÁCTICA E2E-4 · el endpoint /salud responde «ok» y el pie de página muestra la versión
# TODO: escribe aquí tu prueba (consulta guias/guia_pruebas.md)
