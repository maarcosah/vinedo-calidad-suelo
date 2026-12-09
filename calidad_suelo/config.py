"""Constantes compartidas por todo el componente."""

SEMILLA = 42

COLUMNAS_NUMERICAS = [
    "humedad_pct",
    "ph",
    "temperatura_suelo_c",
    "conductividad_ds_m",
    "materia_organica_pct",
    "nitrogeno_mg_kg",
    "radiacion_mj_m2",
    "altitud_m",
]
COLUMNAS_CATEGORICAS = ["variedad", "orientacion"]
OBJETIVO = "indice_calidad_suelo"

# Rango físico razonable de cada sensor: fuera de él, la lectura es un fallo.
RANGOS_VALIDOS = {
    "humedad_pct": (0, 100),
    "ph": (0, 14),
    "temperatura_suelo_c": (-10, 60),
    "conductividad_ds_m": (0, 20),
    "materia_organica_pct": (0, 100),
    "nitrogeno_mg_kg": (0, 2000),
    "radiacion_mj_m2": (0, 40),
}
