"""Acceso a las lecturas almacenadas en una base de datos relacional."""

from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text


class RepositorioSQL:
    """Lecturas en una base de datos (SQLite, PostgreSQL...) mediante SQLAlchemy.

    Tiene la misma interfaz pública que ``RepositorioLecturas``, de modo que el
    resto del componente no sabe de dónde vienen los datos.

    Args:
        url: URL de SQLAlchemy, por ejemplo ``sqlite:///datos/suelo.db`` o
            ``postgresql+psycopg2://usuario:clave@localhost:5432/suelo``.
        tabla: Nombre de la tabla de lecturas.

    Raises:
        ValueError: Si el nombre de la tabla no es un identificador válido.
    """

    def __init__(self, url: str, tabla: str = "lecturas") -> None:
        if not tabla.isidentifier():
            raise ValueError(f"Nombre de tabla no válido: {tabla!r}")
        self.url = url
        self.tabla = tabla
        self._motor = create_engine(url)

    def guardar(self, df: pd.DataFrame) -> int:
        """Escribe las lecturas en la tabla, reemplazando su contenido.

        Args:
            df: Lecturas a guardar.

        Returns:
            Número de filas escritas.
        """
        df.to_sql(self.tabla, self._motor, if_exists="replace", index=False)
        return len(df)

    def cargar(self) -> pd.DataFrame:
        """Lee todas las lecturas y convierte la columna ``fecha``.

        Returns:
            DataFrame con una fila por lectura.
        """
        df = pd.read_sql_query(text(f"SELECT * FROM {self.tabla}"), self._motor)
        df["fecha"] = pd.to_datetime(df["fecha"], format="%Y-%m-%d")
        return df

    def filtrar_por_parcela(self, parcela_id: str) -> pd.DataFrame:
        """Devuelve las lecturas de una parcela con una consulta parametrizada.

        Args:
            parcela_id: Identificador de la parcela, por ejemplo ``"P03"``.

        Returns:
            DataFrame con las lecturas de esa parcela (vacío si no existe).
        """
        consulta = text(f"SELECT * FROM {self.tabla} WHERE parcela_id = :parcela")
        df = pd.read_sql_query(consulta, self._motor, params={"parcela": parcela_id})
        df["fecha"] = pd.to_datetime(df["fecha"], format="%Y-%m-%d")
        return df

    def cerrar(self) -> None:
        """Libera las conexiones del motor."""
        self._motor.dispose()
