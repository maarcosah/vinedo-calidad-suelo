"""Métricas de evaluación del modelo."""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def media(valores: Sequence[float]) -> float:
    """Calcula la media aritmética de una secuencia de números.

    Args:
        valores: Secuencia no vacía de números.

    Returns:
        La media aritmética.

    Raises:
        ValueError: Si la secuencia está vacía.

    Examples:
        >>> media([7, 8, 9])
        8.0
        >>> media([10])
        10.0
    """
    if len(valores) == 0:
        raise ValueError("No se puede calcular la media de una secuencia vacía")
    return sum(valores) / len(valores)


def evaluar(y_real: Sequence[float], y_pred: Sequence[float]) -> dict[str, float]:
    """Calcula las métricas de regresión de unas predicciones.

    Args:
        y_real: Valores reales del índice de calidad.
        y_pred: Valores predichos, en el mismo orden y con la misma longitud.

    Returns:
        Diccionario ``{"mae", "rmse", "r2"}`` con valores redondeados a 4
        decimales. Una predicción perfecta da MAE 0, RMSE 0 y R² 1.

    Raises:
        ValueError: Si ``y_real`` e ``y_pred`` tienen longitudes distintas.

    Examples:
        >>> evaluar([10, 20, 30], [10, 20, 30])
        {'mae': 0.0, 'rmse': 0.0, 'r2': 1.0}
    """
    if len(y_real) != len(y_pred):
        raise ValueError("y_real e y_pred deben tener la misma longitud")
    return {
        "mae": round(float(mean_absolute_error(y_real, y_pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_real, y_pred))), 4),
        "r2": round(float(r2_score(y_real, y_pred)), 4),
    }


def error_medio_por_parcela(
    parcelas: Iterable[str],
    y_real: Iterable[float],
    y_pred: Iterable[float],
    todas_las_parcelas: Iterable[str],
) -> dict[str, float]:
    """Calcula el error absoluto medio de cada parcela.

    Args:
        parcelas: Parcela de cada predicción.
        y_real: Valores reales.
        y_pred: Valores predichos.
        todas_las_parcelas: Parcelas que deben aparecer en el resultado.

    Returns:
        Diccionario ``{parcela: error medio}``. Las parcelas sin ninguna
        predicción devuelven ``NaN`` en lugar de provocar un error.

    Examples:
        >>> errores = error_medio_por_parcela(["P01", "P01"], [10, 20], [12, 16], ["P01", "P02"])
        >>> errores["P01"]
        3.0
        >>> import math
        >>> math.isnan(errores["P02"])
        True
    """
    errores: dict[str, list[float]] = {p: [] for p in todas_las_parcelas}
    for parcela, real, pred in zip(parcelas, y_real, y_pred):
        errores[parcela].append(abs(real - pred))
    return {p: media(e) if e else math.nan for p, e in errores.items()}
