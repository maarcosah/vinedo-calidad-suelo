"""Comprueba que el entorno activo tiene todo lo necesario.

Uso: python scripts/verificar_entorno.py
"""

import importlib
import importlib.metadata
import sys

# (nombre del módulo a importar, nombre del paquete en pip)
REQUISITOS = [
    ("numpy", "numpy"),
    ("pandas", "pandas"),
    ("sklearn", "scikit-learn"),
    ("matplotlib", "matplotlib"),
    ("seaborn", "seaborn"),
    ("PIL", "pillow"),
    ("flask", "flask"),
    ("sqlalchemy", "sqlalchemy"),
    ("pytest", "pytest"),
    ("pytest_cov", "pytest-cov"),
    ("pytest_html", "pytest-html"),
    ("pytest_bdd", "pytest-bdd"),
    ("hypothesis", "hypothesis"),
    ("syrupy", "syrupy"),
]
# Solo se necesitan en partes concretas: se informa, pero no se considera un fallo
OPCIONALES = [
    ("playwright", "playwright (Parte E · E2E)"),
    ("testcontainers", "testcontainers (Parte E · Testcontainers)"),
    ("psycopg2", "psycopg2-binary (Parte E · Testcontainers)"),
    ("build", "build (Parte G · empaquetado)"),
    ("twine", "twine (Parte G · publicación)"),
]


def _version(modulo: str, paquete: str) -> str:
    """Importa el módulo (falla si no está) y devuelve la versión instalada del paquete."""
    importlib.import_module(modulo)
    try:
        return importlib.metadata.version(paquete)
    except importlib.metadata.PackageNotFoundError:
        return "?"


def _docker_activo() -> bool:
    try:
        import docker

        cliente = docker.from_env()
        try:
            cliente.ping()
        finally:
            cliente.close()
        return True
    except Exception:
        return False


def main() -> int:
    """Muestra el intérprete en uso y el estado de cada dependencia."""
    print(f"Python {sys.version.split()[0]}")
    print(f"Intérprete: {sys.executable}")
    print(f"Entorno virtual activo: {sys.prefix != sys.base_prefix}")
    print("-" * 56)
    faltan = []
    for modulo, paquete in REQUISITOS:
        try:
            print(f"[ OK  ] {paquete:<14} {_version(modulo, paquete)}")
        except ModuleNotFoundError:
            print(f"[FALTA] {paquete}")
            faltan.append(paquete)
    print("-" * 56)
    print("Opcionales (según la parte de la práctica):")
    for modulo, descripcion in OPCIONALES:
        try:
            importlib.import_module(modulo)
            print(f"[ OK  ] {descripcion}")
        except ModuleNotFoundError:
            print(f"[  -  ] {descripcion}: no instalado")
    print(f"[{' OK ' if _docker_activo() else '  - '} ] Docker en marcha (necesario para Testcontainers)")
    if faltan:
        print(f"\nFaltan {len(faltan)} paquete(s): {', '.join(faltan)}")
        return 1
    print("\nEntorno correcto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
