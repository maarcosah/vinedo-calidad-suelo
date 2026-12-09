"""Modelo de regresión del índice de calidad del suelo."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge

from ..config import SEMILLA


class RegresorCalidadSuelo:
    """Envuelve un regresor de scikit-learn con una interfaz propia.

    Args:
        tipo: ``"bosque"`` (RandomForest) o ``"ridge"`` (regresión lineal).
        semilla: Semilla para que el entrenamiento sea reproducible.
        n_arboles: Número de árboles (solo para ``"bosque"``).

    Raises:
        ValueError: Si ``tipo`` no está soportado.
    """

    TIPOS = ("bosque", "ridge")

    def __init__(self, tipo: str = "bosque", semilla: int = SEMILLA, n_arboles: int = 200) -> None:
        if tipo not in self.TIPOS:
            raise ValueError(f"Tipo de modelo no soportado: {tipo!r}. Usa uno de {self.TIPOS}")
        self.tipo = tipo
        if tipo == "bosque":
            self.modelo = RandomForestRegressor(
                n_estimators=n_arboles, random_state=semilla, n_jobs=-1
            )
        else:
            self.modelo = Ridge(alpha=1.0)
        self.entrenado = False

    def entrenar(self, X: pd.DataFrame, y: pd.Series) -> "RegresorCalidadSuelo":
        """Entrena el modelo y devuelve ``self`` para poder encadenar llamadas.

        Args:
            X: Variables de entrada.
            y: Índice de calidad real.

        Returns:
            El propio regresor, ya entrenado.
        """
        self.modelo.fit(X, y)
        self.entrenado = True
        return self

    def predecir(self, X: pd.DataFrame):
        """Predice el índice de calidad del suelo.

        Args:
            X: Variables de entrada con las mismas columnas que en el entrenamiento.

        Returns:
            Array con una predicción por fila.

        Raises:
            RuntimeError: Si el modelo todavía no está entrenado.
        """
        if not self.entrenado:
            raise RuntimeError("El modelo todavía no está entrenado")
        return self.modelo.predict(X)

    def importancias(self) -> pd.Series:
        """Devuelve la importancia de cada variable en el bosque aleatorio.

        Returns:
            Serie con una importancia por columna de entrenamiento, ordenada de
            mayor a menor. Las importancias suman 1.

        Raises:
            ValueError: Si el modelo no es de tipo ``"bosque"`` (Ridge no las expone).
            RuntimeError: Si el modelo todavía no está entrenado.
        """
        if self.tipo != "bosque":
            raise ValueError("Solo el bosque aleatorio expone importancias")
        if not self.entrenado:
            raise RuntimeError("El modelo todavía no está entrenado")
        serie = pd.Series(self.modelo.feature_importances_, index=self.modelo.feature_names_in_)
        return serie.sort_values(ascending=False)

    def guardar(self, ruta: str | Path) -> Path:
        """Guarda el regresor en disco con joblib.

        Args:
            ruta: Fichero de destino (por ejemplo ``modelo.joblib``).

        Returns:
            La ruta escrita.
        """
        ruta = Path(ruta)
        joblib.dump(self, ruta)
        return ruta

    @staticmethod
    def cargar(ruta: str | Path) -> "RegresorCalidadSuelo":
        """Carga un regresor guardado con :meth:`guardar`.

        Args:
            ruta: Fichero generado previamente.

        Returns:
            El regresor restaurado.
        """
        return joblib.load(ruta)
