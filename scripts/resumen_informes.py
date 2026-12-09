"""Resume los informes de pruebas de la carpeta informes/ en tablas Markdown.

Lee (si existen):
  informes/junit.xml       -> resultados de pytest (JUnit XML)
  informes/cobertura.xml   -> cobertura de código (Cobertura XML de pytest-cov)
  informes/bdd.json        -> escenarios BDD (Cucumber JSON de pytest-bdd)

Uso:  python scripts/resumen_informes.py            (pega la salida en tu informe)
"""

import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

INFORMES = Path("informes")


def resumen_junit(ruta: Path) -> str:
    """Tabla con el total de pruebas y el desglose por fichero."""
    suites = ET.parse(ruta).getroot()
    casos = list(suites.iter("testcase"))
    por_fichero: dict[str, Counter] = {}
    for caso in casos:
        fichero = caso.get("classname", "?").replace(".", "/") + ".py"
        estado = "fallidas" if caso.find("failure") is not None or caso.find("error") is not None else (
            "saltadas" if caso.find("skipped") is not None else "superadas")
        por_fichero.setdefault(fichero, Counter())[estado] += 1
    total = Counter()
    for c in por_fichero.values():
        total.update(c)
    filas = ["| Fichero | Superadas | Fallidas | Saltadas |", "|---|---:|---:|---:|"]
    for fichero, c in sorted(por_fichero.items()):
        filas.append(f"| `{fichero}` | {c['superadas']} | {c['fallidas']} | {c['saltadas']} |")
    filas.append(f"| **Total ({len(casos)})** | **{total['superadas']}** | **{total['fallidas']}** | **{total['saltadas']}** |")
    return "\n".join(filas)


def resumen_cobertura(ruta: Path) -> str:
    """Tabla con la cobertura de líneas y de ramas por módulo."""
    raiz = ET.parse(ruta).getroot()
    filas = ["| Módulo | Líneas | Ramas |", "|---|---:|---:|"]
    for clase in sorted(raiz.iter("class"), key=lambda c: c.get("filename")):
        filas.append(f"| `{clase.get('filename')}` | {float(clase.get('line-rate')) * 100:.0f} % | "
                     f"{float(clase.get('branch-rate')) * 100:.0f} % |")
    filas.append(f"| **Total** | **{float(raiz.get('line-rate')) * 100:.1f} %** | **{float(raiz.get('branch-rate')) * 100:.1f} %** |")
    return "\n".join(filas)


def resumen_bdd(ruta: Path) -> str:
    """Tabla con los escenarios BDD agrupados por característica (feature)."""
    filas = ["| Característica | Escenarios | Superados |", "|---|---:|---:|"]
    for feature in json.loads(ruta.read_text(encoding="utf-8")):
        escenarios = feature.get("elements", [])
        ok = sum(all(p["result"]["status"] == "passed" for p in e["steps"]) for e in escenarios)
        filas.append(f"| {feature['name']} | {len(escenarios)} | {ok} |")
    return "\n".join(filas)


def main() -> int:
    """Imprime un resumen por cada informe encontrado."""
    secciones = [("Resultados de las pruebas (JUnit)", "junit.xml", resumen_junit),
                 ("Cobertura de código", "cobertura.xml", resumen_cobertura),
                 ("Escenarios BDD", "bdd.json", resumen_bdd)]
    encontrados = 0
    for titulo, nombre, funcion in secciones:
        ruta = INFORMES / nombre
        if ruta.exists():
            print(f"### {titulo}\n\n{funcion(ruta)}\n")
            encontrados += 1
        else:
            print(f"### {titulo}\n\n_No se encontró `{ruta}`: genera el informe antes (ver guias/guia_pruebas.md)._\n")
    return 0 if encontrados else 1


if __name__ == "__main__":
    sys.exit(main())
