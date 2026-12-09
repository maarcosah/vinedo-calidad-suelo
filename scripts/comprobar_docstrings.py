"""Lista las funciones, clases y métodos públicos que no tienen docstring.

Uso: python scripts/comprobar_docstrings.py
"""

import ast
import sys
from pathlib import Path


def sin_docstring(ruta: Path) -> list[str]:
    """Devuelve los elementos públicos de un fichero que carecen de docstring.

    Args:
        ruta: Fichero .py a analizar.

    Returns:
        Lista de descripciones ``fichero:línea nombre``.
    """
    try:
        arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    except SyntaxError as error:
        return [f"{ruta}:{error.lineno} no se puede analizar (error de sintaxis): corrígelo primero"]
    pendientes = []
    if ast.get_docstring(arbol) is None:
        pendientes.append(f"{ruta}:1 (módulo)")
    for nodo in ast.walk(arbol):
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if not nodo.name.startswith("_") and ast.get_docstring(nodo) is None:
                pendientes.append(f"{ruta}:{nodo.lineno} {nodo.name}")
    return pendientes


def main() -> int:
    """Recorre el paquete y muestra el resultado."""
    pendientes = []
    for ruta in sorted(Path("calidad_suelo").rglob("*.py")):
        pendientes += sin_docstring(ruta)
    if pendientes:
        print(f"Faltan {len(pendientes)} docstring(s):")
        print("\n".join(f"  - {p}" for p in pendientes))
        return 1
    print("Todos los elementos públicos tienen docstring.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
