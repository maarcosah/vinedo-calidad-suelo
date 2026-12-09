"""Generador de datos sintéticos de calidad del suelo en viñedos.

Cada fila es una lectura de sensores en una parcela. El índice de calidad
(0-100) se calcula a partir de las variables del suelo más un ruido
aleatorio. Opcionalmente se inyectan nulos y valores imposibles (fallos de
sensor) para practicar la limpieza de datos.

Uso desde la terminal::

    python -m calidad_suelo.datos.generador --n-registros 2000 --semilla 42
"""

from __future__ import annotations

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

VARIEDADES = ["Tempranillo", "Garnacha", "Palomino", "Pedro Ximénez", "Syrah", "Monastrell"]
ORIENTACIONES = ["Norte", "Sur", "Este", "Oeste"]
COLUMNAS_SENSOR = [
    "humedad_pct",
    "ph",
    "temperatura_suelo_c",
    "conductividad_ds_m",
    "materia_organica_pct",
    "nitrogeno_mg_kg",
    "radiacion_mj_m2",
]


def generar_dataset(
    n_registros: int = 2000,
    n_parcelas: int = 12,
    semilla: int = 42,
    pct_nulos: float = 0.03,
    pct_atipicos: float = 0.01,
    inicio: str = "2024-01-01",
) -> pd.DataFrame:
    """Genera un conjunto de lecturas sintéticas de suelo de viñedo.

    Args:
        n_registros: Número de lecturas (filas) a producir.
        n_parcelas: Número de parcelas distintas (P01, P02, ...).
        semilla: Semilla del generador aleatorio (misma semilla, mismos datos).
        pct_nulos: Proporción (0-1) de valores nulos en cada sensor.
        pct_atipicos: Proporción (0-1) de valores imposibles por sensor.
        inicio: Fecha inicial (AAAA-MM-DD); las lecturas cubren un año.

    Returns:
        DataFrame con una fila por lectura. La columna ``fecha`` es texto ISO
        (AAAA-MM-DD) y el objetivo es ``indice_calidad_suelo``.

    Raises:
        ValueError: Si algún parámetro está fuera de rango.

    Examples:
        >>> generar_dataset(3, n_parcelas=1).shape
        (3, 14)
    """
    if n_registros < 1 or n_parcelas < 1:
        raise ValueError("n_registros y n_parcelas deben ser mayores que 0")
    if not (0 <= pct_nulos < 1 and 0 <= pct_atipicos < 1):
        raise ValueError("pct_nulos y pct_atipicos deben estar en [0, 1)")

    rng = np.random.default_rng(semilla)
    n = n_registros

    # --- Características fijas de cada parcela -------------------------------
    parcelas = pd.DataFrame(
        {
            "parcela_id": [f"P{i:02d}" for i in range(1, n_parcelas + 1)],
            "variedad": rng.choice(VARIEDADES, n_parcelas),
            "orientacion": rng.choice(ORIENTACIONES, n_parcelas),
            "altitud_m": rng.integers(80, 900, n_parcelas),
            "ph_base": rng.normal(7.4, 0.5, n_parcelas).clip(5.8, 8.4),
            "mo_base": rng.normal(1.8, 0.5, n_parcelas).clip(0.5, 3.5),
            "ce_base": rng.gamma(2.0, 0.45, n_parcelas).clip(0.2, 4.0),
            "n_base": rng.normal(45, 12, n_parcelas).clip(15, 90),
        }
    )
    efecto_variedad = dict(zip(VARIEDADES, rng.normal(0, 2.0, len(VARIEDADES))))
    efecto_orientacion = {"Norte": 1.0, "Sur": -1.5, "Este": 0.3, "Oeste": -0.3}

    # --- Lecturas: parcela y fecha de cada una -------------------------------
    p = parcelas.iloc[rng.integers(0, n_parcelas, n)].reset_index(drop=True)
    fechas = pd.Timestamp(inicio) + pd.to_timedelta(rng.integers(0, 365, n), unit="D")
    estacion = np.sin(2 * np.pi * (fechas.day_of_year.to_numpy() - 110) / 365)
    altitud = p["altitud_m"].to_numpy()
    es_sur = (p["orientacion"] == "Sur").to_numpy()
    es_norte = (p["orientacion"] == "Norte").to_numpy()

    # --- Variables del suelo -------------------------------------------------
    temperatura = 16 + 11 * estacion - 0.005 * (altitud - 400) + rng.normal(0, 1.5, n)
    humedad = (26 - 11 * estacion + 2.0 * es_norte - 2.0 * es_sur + rng.normal(0, 3, n)).clip(5, 45)
    radiacion = (15 + 10 * estacion + 1.0 * es_sur + rng.normal(0, 2, n)).clip(2, 32)
    nitrogeno = (p["n_base"].to_numpy() + rng.normal(0, 6, n)).clip(5, None)
    ph = p["ph_base"].to_numpy() + rng.normal(0, 0.1, n)
    materia = (p["mo_base"].to_numpy() + rng.normal(0, 0.15, n)).clip(0.2, None)
    conductividad = (
        p["ce_base"].to_numpy() * (1 + 0.012 * (26 - humedad)) + rng.normal(0, 0.08, n)
    ).clip(0.05, None)

    # --- Índice de calidad (objetivo) ----------------------------------------
    f_ph = np.exp(-0.5 * ((ph - 7.0) / 0.9) ** 2)
    f_hum = np.exp(-0.5 * ((humedad - 27) / 9) ** 2)
    f_temp = np.exp(-0.5 * ((temperatura - 18) / 10) ** 2)
    f_ce = 1 / (1 + np.exp(2.5 * (conductividad - 2.0)))
    f_mo = 1 - np.exp(-materia / 1.5)
    f_n = 1 - np.exp(-nitrogeno / 40)
    puntuacion = (
        100 * (0.22 * f_ph + 0.20 * f_hum + 0.12 * f_temp + 0.16 * f_ce + 0.18 * f_mo + 0.12 * f_n)
        + p["variedad"].map(efecto_variedad).to_numpy()
        + p["orientacion"].map(efecto_orientacion).to_numpy()
        + rng.normal(0, 2.5, n)
    )

    df = pd.DataFrame(
        {
            "parcela_id": p["parcela_id"],
            "fecha": fechas,
            "variedad": p["variedad"],
            "orientacion": p["orientacion"],
            "altitud_m": altitud,
            "humedad_pct": humedad,
            "ph": ph,
            "temperatura_suelo_c": temperatura,
            "conductividad_ds_m": conductividad,
            "materia_organica_pct": materia,
            "nitrogeno_mg_kg": nitrogeno,
            "radiacion_mj_m2": radiacion,
            "indice_calidad_suelo": np.clip(puntuacion, 0, 100),
        }
    )
    df = df.sort_values(["fecha", "parcela_id"]).reset_index(drop=True)
    df.insert(0, "registro_id", np.arange(1, n + 1))
    df = df.round(
        {
            "humedad_pct": 2,
            "ph": 2,
            "temperatura_suelo_c": 2,
            "conductividad_ds_m": 3,
            "materia_organica_pct": 2,
            "nitrogeno_mg_kg": 1,
            "radiacion_mj_m2": 2,
            "indice_calidad_suelo": 2,
        }
    )

    # --- Problemas de calidad de datos (fallos de sensor) --------------------
    imposibles = {
        "humedad_pct": [-1.0, 105.0, 999.0],
        "ph": [-1.0, 15.0, 99.0],
        "temperatura_suelo_c": [-99.0, 85.0, 999.0],
        "conductividad_ds_m": [-1.0, -9.99, 99.0],
    }
    for columna, opciones in imposibles.items():
        mascara = rng.random(n) < pct_atipicos
        df.loc[mascara, columna] = rng.choice(opciones, int(mascara.sum()))
    for columna in COLUMNAS_SENSOR:
        mascara = rng.random(n) < pct_nulos
        df.loc[mascara, columna] = np.nan

    df["fecha"] = df["fecha"].dt.strftime("%Y-%m-%d")
    return df


def guardar_dataset(df: pd.DataFrame, ruta: str | Path, formato: str = "csv") -> list[Path]:
    """Guarda el dataset como CSV, SQLite o ambos.

    Args:
        df: DataFrame a guardar.
        ruta: Ruta base; la extensión se ajusta al formato (.csv / .db).
        formato: ``"csv"``, ``"sqlite"`` o ``"ambos"``.

    Returns:
        Lista con las rutas de los ficheros escritos.

    Raises:
        ValueError: Si el formato no es válido.
    """
    if formato not in ("csv", "sqlite", "ambos"):
        raise ValueError(f"Formato no válido: {formato!r}")
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    escritos: list[Path] = []
    if formato in ("csv", "ambos"):
        destino = ruta.with_suffix(".csv")
        df.to_csv(destino, index=False, encoding="utf-8")
        escritos.append(destino)
    if formato in ("sqlite", "ambos"):
        destino = ruta.with_suffix(".db")
        with closing(sqlite3.connect(destino)) as conexion:
            df.to_sql("lecturas", conexion, if_exists="replace", index=False)
        escritos.append(destino)
    return escritos


# --- CLI ---------------------------------------------------------------------
def main() -> None:
    """Punto de entrada de la línea de comandos."""
    parser = argparse.ArgumentParser(description="Genera datos sintéticos de suelo de viñedo")
    parser.add_argument("--n-registros", type=int, default=2000)
    parser.add_argument("--n-parcelas", type=int, default=12)
    parser.add_argument("--semilla", type=int, default=42)
    parser.add_argument("--pct-nulos", type=float, default=0.03)
    parser.add_argument("--pct-atipicos", type=float, default=0.01)
    parser.add_argument("--salida", default="datos/suelo_vinedo", help="Ruta base del fichero")
    parser.add_argument("--formato", choices=["csv", "sqlite", "ambos"], default="csv")
    a = parser.parse_args()
    df = generar_dataset(a.n_registros, a.n_parcelas, a.semilla, a.pct_nulos, a.pct_atipicos)
    for ruta in guardar_dataset(df, a.salida, a.formato):
        print(f"Escrito: {ruta} ({len(df)} filas)")


if __name__ == "__main__":
    main()
