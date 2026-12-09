"""Convierte un informe Markdown (con tablas, código e imágenes) a PDF.

Uso:  python scripts/md_a_pdf.py docs/informe.md docs/informe_final.pdf

Necesita:  pip install markdown xhtml2pdf   (están en requirements-extra.txt)

Limitación: la fuente del PDF solo dibuja caracteres latinos (acentos, ñ, ¿, ¡, «», º...).
Los símbolos que no puede dibujar (flechas, ✓, ✅, ≥...) se sustituyen por texto equivalente
y el script avisa de cualquier otro carácter que no pueda representar.
Alternativas con mejor aspecto: extensión «Markdown PDF» de VS Code, o imprimir a PDF desde el navegador.
"""

import sys
from pathlib import Path

SUSTITUCIONES = {
    "→": "->", "←": "<-", "↑": "^", "↓": "v", "≥": ">=", "≤": "<=", "≠": "!=", "≈": "~",
    "✅": "[OK]", "✓": "[OK]", "✔": "[OK]", "❌": "[X]", "✗": "[X]", "⚠️": "(!)", "⚠": "(!)",
    "📸": "[captura]", "🔎": "", "💡": "", "✏️": "", "✏": "", "🔒": "", "🔬": "", "🤔": "",
    "–": "-", "—": "-", "“": '"', "”": '"', "‘": "'", "’": "'", "…": "...", "•": "-",
}


def preparar_texto(texto: str) -> tuple[str, set[str]]:
    """Sustituye los símbolos conocidos y devuelve también los caracteres que no se podrán dibujar."""
    for simbolo, reemplazo in SUSTITUCIONES.items():
        texto = texto.replace(simbolo, reemplazo)
    no_dibujables = {c for c in texto if ord(c) > 255 and c not in "\n\t"}
    return texto, no_dibujables


def convertir(origen: Path, destino: Path) -> int:
    """Genera el PDF; devuelve 0 si todo fue bien."""
    try:
        import markdown
        from xhtml2pdf import pisa
    except ModuleNotFoundError:
        print("Faltan librerías: pip install markdown xhtml2pdf")
        return 2
    texto, raros = preparar_texto(origen.read_text(encoding="utf-8"))
    if raros:
        print(f"AVISO: estos caracteres no se pueden dibujar en el PDF: {' '.join(sorted(raros))}")
    cuerpo = markdown.markdown(texto, extensions=["tables", "fenced_code", "sane_lists"])
    estilo = ("<style>@page{size:A4;margin:1.8cm} body{font-family:Helvetica;font-size:9.5pt}"
              "h1{font-size:18pt} h2{font-size:13pt;margin-top:14pt} table{width:100%}"
              "td,th{border:1px solid #888;padding:3px;font-size:8.5pt} th{background:#e8e8e8}"
              "code,pre{font-family:Courier;font-size:8pt;background:#f0f0f0} img{width:15cm}</style>")
    destino.parent.mkdir(parents=True, exist_ok=True)
    with open(destino, "wb") as salida:
        resultado = pisa.CreatePDF(
            f"<html><head><meta charset='utf-8'>{estilo}</head><body>{cuerpo}</body></html>",
            dest=salida, path=str(origen))  # path = fichero; su carpeta es la base de las imágenes
    if resultado.err:
        print(f"ERROR: la conversión terminó con {resultado.err} error(es)")
        return 1
    print(f"PDF generado: {destino} ({destino.stat().st_size // 1024} KB)")
    return 0


def main() -> int:
    """Lee los argumentos y convierte."""
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    return convertir(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    sys.exit(main())
