"""Limpieza, codificación y partición de los datos de suelo."""

from __future__ import annotations

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from .config import (
    COLUMNAS_CATEGORICAS,
    COLUMNAS_NUMERICAS,
    OBJETIVO,
    RANGOS_VALIDOS,
    SEMILLA,
)


def filtrar_valores_imposibles(df: pd.DataFrame, rangos: dict | None = None) -> pd.DataFrame:
    """Elimina las filas con lecturas fuera de su rango físico.

    Los valores nulos se conservan: se tratan después en ``preparar_matriz``.

    Args:
        df: Lecturas de los sensores.
        rangos: Diccionario ``{columna: (mínimo, máximo)}``. Por defecto se
            usa ``config.RANGOS_VALIDOS``.

    Returns:
        Copia del DataFrame sin las filas con valores imposibles.
    """
    rangos = RANGOS_VALIDOS if rangos is None else rangos
    es_valida = pd.Series(True, index=df.index)
    for columna, (minimo, maximo) in rangos.items():
        fuera_de_rango = (df[columna] < minimo) | (df[columna] > maximo)
        es_valida &= ~fuera_de_rango
    return df[es_valida].copy()


def preparar_matriz(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Construye la matriz de entrada ``X`` y el objetivo ``y`` para el modelo.

    Se descartan las filas con algún nulo en las columnas de entrada o en el
    objetivo, y las columnas categóricas se codifican en *one-hot*.

    Args:
        df: Lecturas ya filtradas, con las columnas de ``config.COLUMNAS_NUMERICAS``,
            ``config.COLUMNAS_CATEGORICAS`` y ``config.OBJETIVO``.

    Returns:
        Tupla ``(X, y)`` con el mismo índice y sin nulos. ``X`` solo tiene
        columnas numéricas (``variedad_*`` y ``orientacion_*`` son 0/1).

    Raises:
        KeyError: Si falta alguna de las columnas necesarias.
    """
    columnas = COLUMNAS_NUMERICAS + COLUMNAS_CATEGORICAS
    # Se eliminan los nulos de entrada Y de objetivo a la vez: X e y conservan el mismo índice
    completas = df[columnas + [OBJETIVO]].dropna()
    X = pd.get_dummies(completas[columnas], columns=COLUMNAS_CATEGORICAS, dtype=float)
    y = completas[OBJETIVO]
    return X, y


def dividir_y_escalar(
    X: pd.DataFrame,
    y: pd.Series,
    test_size: float = 0.2,
    semilla: int = SEMILLA,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, StandardScaler]:
    """Divide en entrenamiento y prueba, y estandariza las variables.

    El escalador se ajusta únicamente con el conjunto de entrenamiento para
    evitar fuga de datos (data leakage).

    Args:
        X: Matriz de entrada.
        y: Objetivo.
        test_size: Proporción de filas para prueba (entre 0 y 1).
        semilla: Semilla de la partición.

    Returns:
        Tupla ``(X_ent, X_pru, y_ent, y_pru, escalador)``.

    Raises:
        ValueError: Si ``test_size`` no está entre 0 y 1.
    """
    if not 0 < test_size < 1:
        raise ValueError(f"test_size debe estar entre 0 y 1 (sin incluirlos): {test_size}")
    # Primero se parte y DESPUÉS se ajusta el escalador, solo con el entrenamiento:
    # así las medias y desviaciones no incluyen información del conjunto de prueba.
    X_ent, X_pru, y_ent, y_pru = train_test_split(X, y, test_size=test_size, random_state=semilla)
    escalador = StandardScaler().fit(X_ent)
    X_ent_esc = pd.DataFrame(escalador.transform(X_ent), columns=X.columns, index=X_ent.index)
    X_pru_esc = pd.DataFrame(escalador.transform(X_pru), columns=X.columns, index=X_pru.index)
    return X_ent_esc, X_pru_esc, y_ent, y_pru, escalador
