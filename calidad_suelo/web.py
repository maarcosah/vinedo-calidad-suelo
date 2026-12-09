"""Aplicación web mínima para estimar la calidad del suelo de una parcela.

Se usa para las pruebas funcionales y de extremo a extremo (E2E).

Uso desde la terminal::

    python -m calidad_suelo.web          # http://127.0.0.1:5000
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from flask import Flask, jsonify, render_template_string, request

from . import __version__
from .config import COLUMNAS_CATEGORICAS, COLUMNAS_NUMERICAS, OBJETIVO, RANGOS_VALIDOS, SEMILLA
from .datos.generador import ORIENTACIONES, VARIEDADES, generar_dataset
from .modelos.regresor import RegresorCalidadSuelo
from .preprocesado import dividir_y_escalar, filtrar_valores_imposibles, preparar_matriz

# (campo, etiqueta que ve la persona usuaria, mínimo, máximo, valor inicial)
CAMPOS = [
    ("humedad_pct", "Humedad (%)", *RANGOS_VALIDOS["humedad_pct"], 25),
    ("ph", "pH", *RANGOS_VALIDOS["ph"], 7.0),
    ("temperatura_suelo_c", "Temperatura del suelo (°C)", *RANGOS_VALIDOS["temperatura_suelo_c"], 18),
    ("conductividad_ds_m", "Conductividad (dS/m)", *RANGOS_VALIDOS["conductividad_ds_m"], 1.0),
    ("materia_organica_pct", "Materia orgánica (%)", *RANGOS_VALIDOS["materia_organica_pct"], 2.0),
    ("nitrogeno_mg_kg", "Nitrógeno (mg/kg)", *RANGOS_VALIDOS["nitrogeno_mg_kg"], 45),
    ("radiacion_mj_m2", "Radiación (MJ/m²)", *RANGOS_VALIDOS["radiacion_mj_m2"], 15),
    ("altitud_m", "Altitud (m)", 0, 3000, 300),
]

PLANTILLA = """<!doctype html>
<html lang="es">
<head><meta charset="utf-8"><title>Calidad del suelo en viñedos</title></head>
<body>
  <h1>Calidad del suelo en viñedos</h1>
  <form method="post" action="/predecir">
    {% for campo, etiqueta, minimo, maximo, inicial in campos %}
    <p>
      <label for="{{ campo }}">{{ etiqueta }}</label>
      <input id="{{ campo }}" name="{{ campo }}" type="text" value="{{ valores.get(campo, inicial) }}">
    </p>
    {% endfor %}
    <p>
      <label for="variedad">Variedad</label>
      <select id="variedad" name="variedad">
        {% for v in variedades %}<option value="{{ v }}" {{ 'selected' if v == valores.get('variedad') }}>{{ v }}</option>{% endfor %}
      </select>
    </p>
    <p>
      <label for="orientacion">Orientación</label>
      <select id="orientacion" name="orientacion">
        {% for o in orientaciones %}<option value="{{ o }}" {{ 'selected' if o == valores.get('orientacion') }}>{{ o }}</option>{% endfor %}
      </select>
    </p>
    <button type="submit">Estimar calidad</button>
  </form>
  {% if error %}<p data-testid="error" role="alert">{{ error }}</p>{% endif %}
  {% if indice is not none %}
  <p data-testid="resultado">Índice de calidad estimado: {{ "%.1f"|format(indice) }}</p>
  <p data-testid="categoria">Calidad {{ categoria }}</p>
  {% endif %}
  <footer>Versión {{ version }}</footer>
</body>
</html>"""


@dataclass
class Componentes:
    """Modelo entrenado y todo lo necesario para usarlo con datos nuevos."""

    modelo: RegresorCalidadSuelo
    escalador: object
    columnas: list[str]


def entrenar_componentes(n_registros: int = 1500, semilla: int = SEMILLA) -> Componentes:
    """Entrena un modelo con datos sintéticos para la aplicación.

    Args:
        n_registros: Tamaño del dataset sintético de entrenamiento.
        semilla: Semilla del dataset y del modelo.

    Returns:
        Modelo, escalador y columnas esperadas.
    """
    df = filtrar_valores_imposibles(generar_dataset(n_registros, semilla=semilla))
    X, y = preparar_matriz(df)
    X_ent, _, y_ent, _, escalador = dividir_y_escalar(X, y, semilla=semilla)
    modelo = RegresorCalidadSuelo(n_arboles=100, semilla=semilla).entrenar(X_ent, y_ent)
    return Componentes(modelo, escalador, list(X.columns))


def validar_entrada(datos: dict) -> tuple[dict, str | None]:
    """Convierte y valida los campos recibidos.

    Args:
        datos: Diccionario campo → texto (por ejemplo ``request.form``).

    Returns:
        Tupla ``(entrada, error)``. Si hay error, ``entrada`` está vacía.
    """
    entrada: dict = {}
    for campo, etiqueta, minimo, maximo, _ in CAMPOS:
        try:
            valor = float(str(datos.get(campo, "")).replace(",", "."))
        except ValueError:
            return {}, f"El campo «{etiqueta}» debe ser un número"
        if not minimo <= valor <= maximo:
            return {}, f"El campo «{etiqueta}» debe estar entre {minimo} y {maximo}"
        entrada[campo] = valor
    if datos.get("variedad") not in VARIEDADES or datos.get("orientacion") not in ORIENTACIONES:
        return {}, "Variedad u orientación no válidas"
    entrada["variedad"] = datos["variedad"]
    entrada["orientacion"] = datos["orientacion"]
    return entrada, None


def estimar_indice(entrada: dict, componentes: Componentes) -> float:
    """Estima el índice de calidad (0-100) de una parcela.

    Args:
        entrada: Campos ya validados (numéricos más ``variedad`` y ``orientacion``).
        componentes: Modelo entrenado y escalador.

    Returns:
        Índice estimado.
    """
    fila = pd.DataFrame([entrada])[COLUMNAS_NUMERICAS + COLUMNAS_CATEGORICAS]
    X = pd.get_dummies(fila, columns=COLUMNAS_CATEGORICAS, dtype=float)
    X = X.reindex(columns=componentes.columnas, fill_value=0.0)
    X_esc = pd.DataFrame(componentes.escalador.transform(X), columns=X.columns)
    return float(componentes.modelo.predecir(X_esc)[0])


def categoria(indice: float) -> str:
    """Clasifica un índice en ``alta`` (≥ 80), ``media`` (≥ 70) o ``baja``.

    Args:
        indice: Índice de calidad.

    Returns:
        La categoría en minúsculas.

    Examples:
        >>> categoria(85)
        'alta'
        >>> categoria(70)
        'media'
        >>> categoria(12.5)
        'baja'
    """
    if indice >= 80:
        return "alta"
    if indice >= 70:
        return "media"
    return "baja"


def crear_app(componentes: Componentes | None = None) -> Flask:
    """Crea la aplicación Flask.

    Args:
        componentes: Modelo ya entrenado. Si es ``None`` se entrena uno de demostración.

    Returns:
        Aplicación lista para ejecutarse o para probarse con ``app.test_client()``.
    """
    componentes = componentes or entrenar_componentes()
    app = Flask(__name__)

    def pagina(valores=None, indice=None, error=None):
        """Renderiza la página con el formulario y, si procede, el resultado o el error."""
        return render_template_string(
            PLANTILLA, campos=CAMPOS, variedades=VARIEDADES, orientaciones=ORIENTACIONES,
            valores=valores or {}, indice=indice, categoria=categoria(indice) if indice is not None else None,
            error=error, version=__version__,
        )

    @app.get("/")
    def inicio():
        """Muestra el formulario con los valores iniciales."""
        return pagina()

    @app.post("/predecir")
    def predecir():
        """Valida el formulario enviado y muestra el índice estimado (o el error con código 400)."""
        entrada, error = validar_entrada(request.form)
        if error:
            return pagina(valores=request.form, error=error), 400
        return pagina(valores=request.form, indice=estimar_indice(entrada, componentes))

    @app.post("/api/predecir")
    def api_predecir():
        """Versión JSON: recibe los campos y devuelve el índice y su categoría."""
        entrada, error = validar_entrada(request.get_json(silent=True) or {})
        if error:
            return jsonify({"error": error}), 400
        indice = estimar_indice(entrada, componentes)
        return jsonify({"indice": round(indice, 2), "categoria": categoria(indice)})

    @app.get("/salud")
    def salud():
        """Indica que la aplicación está en marcha y qué versión es."""
        return jsonify({"estado": "ok", "version": __version__})

    return app


def main() -> None:
    """Arranca el servidor de desarrollo en http://127.0.0.1:5000."""
    crear_app().run(host="127.0.0.1", port=5000)


if __name__ == "__main__":
    main()
