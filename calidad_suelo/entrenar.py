"""Pipeline de entrenamiento: datos -> limpieza -> modelo -> resultados.

Uso::

    python -m calidad_suelo.entrenar --datos datos/suelo_vinedo.csv
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from .config import SEMILLA
from .datos.repositorio import RepositorioLecturas
from .metricas import error_medio_por_parcela, evaluar
from .modelos.regresor import RegresorCalidadSuelo
from .preprocesado import dividir_y_escalar, filtrar_valores_imposibles, preparar_matriz
from .visualizacion import grafico_importancias, grafico_real_vs_predicho


def ejecutar(
    ruta_datos: str | Path,
    carpeta_salida: str | Path = "resultados",
    tipo: str = "bosque",
    semilla: int = SEMILLA,
    test_size: float = 0.2,
    repositorio=None,
) -> dict:
    """Ejecuta el pipeline completo y guarda modelo, métricas y gráficos.

    Args:
        ruta_datos: Fichero .csv o .db con las lecturas.
        carpeta_salida: Carpeta donde se escriben los resultados.
        tipo: ``"bosque"`` o ``"ridge"``.
        semilla: Semilla de la partición y del modelo.
        test_size: Proporción de filas para prueba.
        repositorio: Origen de datos ya creado (``RepositorioLecturas`` o ``RepositorioSQL``).
            Si es ``None`` se lee ``ruta_datos``.

    Returns:
        Resumen con el tamaño de los conjuntos, las métricas y el error por parcela.
    """
    carpeta = Path(carpeta_salida)
    carpeta.mkdir(parents=True, exist_ok=True)

    df = (repositorio or RepositorioLecturas(ruta_datos)).cargar()
    df = filtrar_valores_imposibles(df)
    X, y = preparar_matriz(df)
    X_ent, X_pru, y_ent, y_pru, _ = dividir_y_escalar(X, y, test_size=test_size, semilla=semilla)

    modelo = RegresorCalidadSuelo(tipo=tipo, semilla=semilla).entrenar(X_ent, y_ent)
    y_pred = modelo.predecir(X_pru)

    por_parcela = error_medio_por_parcela(
        df.loc[y_pru.index, "parcela_id"], y_pru, y_pred, df["parcela_id"].unique()
    )
    resumen = {
        "tipo_modelo": tipo,
        "filas_entrenamiento": len(X_ent),
        "filas_prueba": len(X_pru),
        "metricas": evaluar(y_pru, y_pred),
        "mae_por_parcela": {
            p: (None if math.isnan(v) else round(v, 4)) for p, v in por_parcela.items()
        },
    }

    modelo.guardar(carpeta / "modelo.joblib")
    (carpeta / "metricas.json").write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    grafico_real_vs_predicho(y_pru, y_pred, carpeta / "real_vs_predicho.png")
    if tipo == "bosque":
        grafico_importancias(modelo.importancias(), carpeta / "importancias.png")
    return resumen


def main() -> None:
    """Punto de entrada de la línea de comandos."""
    parser = argparse.ArgumentParser(description="Entrena el modelo de calidad del suelo")
    parser.add_argument("--datos", default="datos/suelo_vinedo.csv")
    parser.add_argument("--salida", default="resultados")
    parser.add_argument("--tipo", choices=RegresorCalidadSuelo.TIPOS, default="bosque")
    parser.add_argument("--semilla", type=int, default=SEMILLA)
    a = parser.parse_args()
    resumen = ejecutar(a.datos, a.salida, a.tipo, a.semilla)
    print(json.dumps(resumen["metricas"], indent=2))
    print(f"Resultados guardados en: {a.salida}/")


if __name__ == "__main__":
    main()
