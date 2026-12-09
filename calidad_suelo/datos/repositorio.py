"""Acceso a las lecturas de los sensores (CSV o SQLite)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

TABLA_LECTURAS = "lecturas"


class RepositorioLecturas:
    """Encapsula el origen de datos de las lecturas de suelo.

    El resto del componente solo usa sus métodos públicos, de modo que
    cambiar de CSV a SQLite no afecta al preprocesado ni al modelo.

    Args:
        ruta: Ruta del fichero .csv o de la base de datos .db / .sqlite.
    """

    def __init__(self, ruta: str | Path) -> None:
        self.ruta = Path(ruta)

    def cargar(self) -> pd.DataFrame:
        """Carga todas las lecturas y convierte la columna ``fecha``.

        Returns:
            DataFrame con una fila por lectura y ``fecha`` como datetime.

        Raises:
            FileNotFoundError: Si la ruta no existe.
            ValueError: Si la extensión del fichero no está soportada.
        """
        if not self.ruta.exists():
            raise FileNotFoundError(f"No existe el fichero de datos: {self.ruta}")

        sufijo = self.ruta.suffix.lower()
        if sufijo == ".csv":
            df = pd.read_csv(self.ruta)
        elif sufijo in (".db", ".sqlite"):
            with closing(sqlite3.connect(self.ruta)) as conexion:
                df = pd.read_sql_query(f"SELECT * FROM {TABLA_LECTURAS}", conexion)
        else:
            raise ValueError(f"Formato no soportado: {sufijo}")

        df["fecha"] = pd.to_datetime(df["fecha"], format="%Y-%m-%d")
        return df

    def filtrar_por_parcela(self, parcela_id: str) -> pd.DataFrame:
        """Devuelve solo las lecturas de una parcela.

        Args:
            parcela_id: Identificador de la parcela, por ejemplo ``"P03"``
                (distingue mayúsculas: ``"p03"`` no existe).

        Returns:
            DataFrame con las lecturas de esa parcela y el índice reiniciado
            (0, 1, 2...). Si la parcela no existe, un DataFrame vacío con las
            mismas columnas.

        Raises:
            FileNotFoundError: Si la ruta del repositorio no existe.
            ValueError: Si la extensión del fichero no está soportada.
        """
        df = self.cargar()
        return df[df["parcela_id"] == parcela_id].reset_index(drop=True)

    def parcelas(self) -> list[str]:
        """Devuelve los identificadores de las parcelas que tienen lecturas.

        Returns:
            Lista de ``parcela_id`` ordenada y sin repetidos (vacía si el
            fichero no tiene filas).

        Raises:
            FileNotFoundError: Si la ruta del repositorio no existe.
            ValueError: Si la extensión del fichero no está soportada.
        """
        return sorted(self.cargar()["parcela_id"].dropna().unique().tolist())
