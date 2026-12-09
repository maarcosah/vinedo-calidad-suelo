"""Gráficos del componente (se guardan en disco, no se muestran)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend sin ventana: válido en terminal, CI y depuración

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402


def grafico_real_vs_predicho(y_real, y_pred, ruta: str | Path) -> Path:
    """Dibuja el índice real frente al predicho y lo guarda como PNG.

    Args:
        y_real: Valores reales.
        y_pred: Valores predichos.
        ruta: Fichero PNG de destino.

    Returns:
        La ruta escrita.
    """
    ruta = Path(ruta)
    fig, ax = plt.subplots(figsize=(5, 5))
    sns.scatterplot(x=list(y_real), y=list(y_pred), alpha=0.5, ax=ax)
    limites = [min(min(y_real), min(y_pred)), max(max(y_real), max(y_pred))]
    ax.plot(limites, limites, "--", color="gray")
    ax.set(xlabel="Índice real", ylabel="Índice predicho", title="Real frente a predicho")
    fig.savefig(ruta, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return ruta


def grafico_importancias(importancias: pd.Series, ruta: str | Path) -> Path:
    """Dibuja un diagrama de barras con la importancia de cada variable.

    Args:
        importancias: Serie ordenada de mayor a menor importancia.
        ruta: Fichero PNG de destino.

    Returns:
        La ruta escrita.
    """
    ruta = Path(ruta)
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.barplot(x=importancias.values, y=importancias.index.tolist(), orient="h", ax=ax)
    ax.set(xlabel="Importancia", title="Variables más influyentes")
    fig.savefig(ruta, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return ruta
