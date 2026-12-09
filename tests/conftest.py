"""Fixtures compartidas por todas las pruebas."""

import numpy as np
import pandas as pd
import pytest
from hypothesis import settings
from PIL import Image

from calidad_suelo.datos.generador import generar_dataset

# Perfil de Hypothesis para clase: pocas ejecuciones y sin límite de tiempo por ejemplo
settings.register_profile("clase", max_examples=25, deadline=None)
settings.load_profile("clase")


@pytest.fixture(scope="session")
def df_sintetico() -> pd.DataFrame:
    """Dataset sintético pequeño y reproducible (600 filas)."""
    return generar_dataset(n_registros=600, semilla=7)


@pytest.fixture
def csv_pequeno(tmp_path, df_sintetico):
    """Escribe el dataset sintético en un CSV temporal y devuelve su ruta."""
    ruta = tmp_path / "suelo.csv"
    df_sintetico.to_csv(ruta, index=False)
    return ruta


@pytest.fixture
def df_manual() -> pd.DataFrame:
    """Cuatro lecturas escritas a mano: dos válidas y dos con humedad imposible."""
    return pd.DataFrame(
        {
            "humedad_pct": [20.0, -1.0, 105.0, 30.0],
            "ph": [7.0, 7.0, 7.0, 7.0],
            "temperatura_suelo_c": [15.0, 15.0, 15.0, 15.0],
            "conductividad_ds_m": [1.0, 1.0, 1.0, 1.0],
            "materia_organica_pct": [2.0, 2.0, 2.0, 2.0],
            "nitrogeno_mg_kg": [40.0, 40.0, 40.0, 40.0],
            "radiacion_mj_m2": [15.0, 15.0, 15.0, 15.0],
        }
    )


@pytest.fixture
def imagen_gradiente() -> Image.Image:
    """Imagen 16x16 determinista (sin aleatoriedad): degradado de rojo a verde."""
    rojo = np.tile(np.arange(0, 256, 16, dtype=np.uint8), (16, 1))
    return Image.fromarray(np.stack([rojo, rojo[:, ::-1], np.full_like(rojo, 128)], axis=-1))
