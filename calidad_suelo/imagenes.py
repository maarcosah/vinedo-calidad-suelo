"""Lectura, escritura y preprocesado de imágenes de muestras de suelo con Pillow.

Cada lectura de sensores puede acompañarse de una «foto» de la muestra. Aquí se
generan fotos sintéticas (más oscuras cuanto más húmedo y rico en materia
orgánica es el suelo), se cargan, se redimensionan y se extraen rasgos con NumPy.

Uso desde la terminal::

    python -m calidad_suelo.imagenes --datos datos/suelo_vinedo.csv --max 48
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

TAMANO_POR_DEFECTO = (64, 64)
FORMATOS_VALIDOS = ("png", "jpg")


def generar_imagen_muestra(
    humedad_pct: float,
    materia_organica_pct: float,
    tamano: tuple[int, int] = TAMANO_POR_DEFECTO,
    semilla: int = 0,
) -> Image.Image:
    """Crea una foto sintética de una muestra de suelo.

    Cuanto más húmedo y rico en materia orgánica, más oscuro es el marrón.

    Args:
        humedad_pct: Humedad del suelo (0-100).
        materia_organica_pct: Materia orgánica (0-100).
        tamano: ``(ancho, alto)`` en píxeles.
        semilla: Semilla del ruido de grano (misma semilla, misma imagen).

    Returns:
        Imagen RGB.

    Raises:
        ValueError: Si el ancho o el alto no son positivos.
    """
    if tamano[0] <= 0 or tamano[1] <= 0:
        raise ValueError(f"El ancho y el alto deben ser positivos: {tamano}")
    rng = np.random.default_rng(semilla)
    oscuridad = np.clip(0.55 * humedad_pct / 45 + 0.45 * materia_organica_pct / 3.5, 0, 1)
    base = np.array([176.0, 132.0, 92.0]) * (1 - 0.65 * oscuridad)
    ruido = rng.normal(0, 12, (tamano[1], tamano[0], 3))
    pixeles = np.clip(base + ruido, 0, 255).astype(np.uint8)
    return Image.fromarray(pixeles)


def guardar_muestras(
    df: pd.DataFrame,
    carpeta: str | Path,
    tamano: tuple[int, int] = TAMANO_POR_DEFECTO,
    formato: str = "png",
) -> list[Path]:
    """Guarda una imagen sintética por cada lectura del DataFrame.

    Args:
        df: Lecturas limpias, con ``registro_id``, ``humedad_pct`` y ``materia_organica_pct``.
        carpeta: Carpeta de destino (se crea si no existe).
        tamano: ``(ancho, alto)`` de cada imagen.
        formato: ``"png"`` o ``"jpg"``.

    Returns:
        Rutas de las imágenes escritas, en el orden de las filas.

    Raises:
        ValueError: Si el formato no es válido.
    """
    if formato not in FORMATOS_VALIDOS:
        raise ValueError(f"Formato de imagen no válido: {formato!r}. Usa uno de {FORMATOS_VALIDOS}")
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []
    for fila in df.itertuples(index=False):
        imagen = generar_imagen_muestra(
            fila.humedad_pct, fila.materia_organica_pct, tamano, semilla=int(fila.registro_id)
        )
        ruta = carpeta / f"muestra_{int(fila.registro_id):05d}.{formato}"
        imagen.save(ruta)
        rutas.append(ruta)
    return rutas


def cargar_imagen(ruta: str | Path) -> Image.Image:
    """Abre una imagen y la convierte a RGB.

    Args:
        ruta: Fichero de imagen.

    Returns:
        Imagen RGB ya cargada en memoria (el fichero queda cerrado).

    Raises:
        FileNotFoundError: Si el fichero no existe.
    """
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(f"No existe la imagen: {ruta}")
    with Image.open(ruta) as imagen:
        return imagen.convert("RGB")


def redimensionar(imagen: Image.Image, tamano: tuple[int, int]) -> Image.Image:
    """Devuelve una copia de la imagen con el tamaño indicado.

    Args:
        imagen: Imagen original (no se modifica).
        tamano: ``(ancho, alto)`` en píxeles; ambos deben ser positivos.

    Returns:
        Imagen nueva con ``imagen.size == tamano``.

    Raises:
        ValueError: Si el ancho o el alto no son positivos.

    Examples:
        >>> redimensionar(Image.new("RGB", (10, 10)), (4, 6)).size
        (4, 6)
    """
    ancho, alto = tamano
    if ancho <= 0 or alto <= 0:
        raise ValueError(f"El ancho y el alto deben ser positivos: {tamano}")
    return imagen.resize((ancho, alto))  # resize devuelve una imagen nueva: la original no cambia


def imagen_a_array(imagen: Image.Image) -> np.ndarray:
    """Convierte una imagen a un array ``(alto, ancho, 3)`` con valores en [0, 1].

    Args:
        imagen: Imagen de cualquier modo (se convierte a RGB).

    Returns:
        Array ``float32`` listo para un modelo.
    """
    return np.asarray(imagen.convert("RGB"), dtype=np.float32) / 255.0


def rasgos_imagen(imagen: Image.Image) -> dict[str, float]:
    """Calcula el color medio y el brillo de una imagen.

    El brillo es ``0.299·R + 0.587·G + 0.114·B`` (media de todos los píxeles).

    Args:
        imagen: Imagen de cualquier modo (se convierte a RGB).

    Returns:
        Diccionario con ``r_medio``, ``g_medio``, ``b_medio`` y ``brillo`` (2 decimales).

    Examples:
        >>> rasgos_imagen(Image.new("RGB", (4, 4), (100, 150, 200)))
        {'r_medio': 100.0, 'g_medio': 150.0, 'b_medio': 200.0, 'brillo': 140.75}
    """
    pixeles = np.asarray(imagen.convert("RGB"), dtype=np.float64)  # forma (alto, ancho, 3)
    r, g, b = (float(pixeles[..., canal].mean()) for canal in range(3))
    return {
        "r_medio": round(r, 2),
        "g_medio": round(g, 2),
        "b_medio": round(b, 2),
        "brillo": round(0.299 * r + 0.587 * g + 0.114 * b, 2),
    }


def extraer_rasgos_carpeta(carpeta: str | Path) -> pd.DataFrame:
    """Extrae los rasgos de todas las imágenes ``muestra_#####.*`` de una carpeta.

    Args:
        carpeta: Carpeta con las imágenes.

    Returns:
        DataFrame con ``registro_id`` y los rasgos de cada imagen.
    """
    filas = []
    for ruta in sorted(Path(carpeta).glob("muestra_*")):
        rasgos = rasgos_imagen(cargar_imagen(ruta))
        filas.append({"registro_id": int(ruta.stem.split("_")[1]), **rasgos})
    return pd.DataFrame(filas)


def crear_mosaico(
    rutas: list[str | Path],
    columnas: int = 4,
    tamano: tuple[int, int] = TAMANO_POR_DEFECTO,
) -> Image.Image:
    """Une varias imágenes en una hoja de contactos (mosaico).

    Args:
        rutas: Imágenes a incluir, en orden de izquierda a derecha y de arriba abajo.
        columnas: Número de columnas del mosaico.
        tamano: ``(ancho, alto)`` de cada celda.

    Returns:
        Imagen RGB de tamaño ``(columnas·ancho, filas·alto)``.

    Raises:
        ValueError: Si no hay imágenes o ``columnas`` es menor que 1.
    """
    if not rutas:
        raise ValueError("No hay imágenes para crear el mosaico")
    if columnas < 1:
        raise ValueError(f"columnas debe ser al menos 1: {columnas}")
    ancho, alto = tamano
    filas = -(-len(rutas) // columnas)  # división entera redondeando hacia arriba (ceil)
    lienzo = Image.new("RGB", (columnas * ancho, filas * alto), "white")
    for posicion, ruta in enumerate(rutas):
        celda = redimensionar(cargar_imagen(ruta), tamano)
        lienzo.paste(celda, ((posicion % columnas) * ancho, (posicion // columnas) * alto))
    return lienzo


def main() -> None:
    """Genera imágenes de muestra, un mosaico y el CSV de rasgos."""
    from .datos.repositorio import RepositorioLecturas
    from .preprocesado import filtrar_valores_imposibles

    parser = argparse.ArgumentParser(description="Genera y analiza imágenes de muestras de suelo")
    parser.add_argument("--datos", default="datos/suelo_vinedo.csv")
    parser.add_argument("--salida", default="datos/imagenes")
    parser.add_argument("--max", type=int, default=48, help="Número máximo de imágenes")
    parser.add_argument("--formato", choices=FORMATOS_VALIDOS, default="png")
    a = parser.parse_args()

    df = filtrar_valores_imposibles(RepositorioLecturas(a.datos).cargar()).dropna().head(a.max)
    rutas = guardar_muestras(df, a.salida, formato=a.formato)
    print(f"{len(rutas)} imágenes guardadas en {a.salida}/")
    mosaico = Path(a.salida) / "mosaico.png"
    crear_mosaico(rutas[:16]).save(mosaico)
    rasgos = extraer_rasgos_carpeta(a.salida)
    rasgos.to_csv(Path(a.salida) / "rasgos.csv", index=False)
    print(f"Mosaico: {mosaico} · Rasgos: {Path(a.salida) / 'rasgos.csv'}")
    print(rasgos.describe().round(2).loc[["mean", "min", "max"]])


if __name__ == "__main__":
    main()
