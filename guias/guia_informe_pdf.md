# Guía del informe final en PDF (Parte H)

Además del **código** y de los **informes de pruebas** (carpeta `informes/`), cada estudiante entrega **un documento PDF** con **explicaciones propias, capturas de pantalla y los informes incorporados**. El PDF es el documento que se lee primero: debe poder entenderse **sin abrir el repositorio**.

## 1. Qué se entrega

| Qué | Dónde | Cómo |
|---|---|---|
| Código, pruebas y documentación | Repositorio de GitHub (`main`, con las etiquetas) | `git push` |
| Informes de pruebas en bruto | `informes/` del repositorio | Se generan con un comando (guía de pruebas, apartado 6) |
| Capturas de pantalla | `docs/capturas/` | `E1_…png`, `C5_…png`… (con el identificador de evidencia) |
| Informe en Markdown | `docs/informe.md` | A partir de `plantilla_informe.md` |
| **PDF final** | **`docs/informe_final_<apellidos>_<nombre>.pdf`** | Generado desde `docs/informe.md` |

En la plataforma del curso se entrega **la URL del repositorio** y **el PDF**.

## 2. Estructura mínima del PDF

1. **Portada:** título, nombre, URL del repositorio, versión final (`v0.2.0`) y fecha.
2. **Índice** (el que genera la plantilla es suficiente).
3. **Una sección por parte (A–G):** qué has hecho, **por qué**, qué ha salido mal y cómo lo resolviste, con las **capturas numeradas** y las tablas rellenadas.
4. **Anexo de informes:** los informes de pruebas **incorporados** (apartado 4).
5. **Conclusiones personales.**

## 3. Cómo deben ser las capturas

- **Legibles:** se debe poder leer el texto al 100 % en el PDF. Recorta solo lo relevante (terminal, panel o ventana), sin pantallas completas llenas de ruido.
- **Identificadas:** nombre de fichero con el id de evidencia y **pie de figura**: *«Figura C5 · Punto de parada condicional `i == 50` y el valor de `acumulado` en el panel Variables»*.
- **Explicadas:** cada captura va acompañada de **al menos una frase** que diga qué demuestra y por qué importa. Una captura sin texto no cuenta.
- **Sin información personal** que no quieras compartir (correo, rutas con tu nombre completo, tokens, contraseñas).

## 4. Cómo incorporar los informes

| Informe | Cómo se incluye en el PDF |
|---|---|
| Resultados de pytest | La tabla de `python scripts/resumen_informes.py` **y** una captura de `informes/pytest.html` abierta en el navegador |
| JUnit XML | La tabla de resumen por fichero (de `resumen_informes.py`) |
| Cobertura | La tabla por módulo **y** una captura de `informes/cobertura_html/index.html` (y la de un módulo con líneas en rojo) |
| BDD | La tabla de escenarios por característica (`resumen_informes.py`) y un fragmento de un `.feature` con su resultado |
| Playwright (E2E) | Una captura de la ejecución, una de la **traza** (`show-trace`) y, si puedes, un fotograma del vídeo |
| Imágenes (Parte D) | El mosaico y la tabla de `rasgos.csv` |
| Empaquetado (Parte G) | `build` + `twine check`, contenido del wheel, `git tag -l`, la Release |

Los ficheros originales **también** están en `informes/` en el repositorio: el PDF los resume y el repositorio los conserva.

## 5. Cómo generar el PDF

Elige **una** de estas opciones y comprueba el resultado (apartado 6).

**Opción A · Extensión «Markdown PDF» de VS Code** (la de mejor aspecto)
Instala la extensión *Markdown PDF* → abre `docs/informe.md` → `Ctrl+Shift+P` → *Markdown PDF: Export (pdf)*. La primera vez descarga un navegador interno y necesita conexión.

**Opción B · Script del proyecto** (solo Python, sin instalar nada más)

```bash
python -m pip install markdown xhtml2pdf              # o: python -m pip install -r requirements-extra.txt
python scripts/md_a_pdf.py docs/informe.md docs/informe_final_<apellidos>_<nombre>.pdf
```

Limitación: la fuente solo dibuja **caracteres latinos** (acentos, ñ, ¿, ¡). Las flechas, ✓, ✅, ≥… se **sustituyen automáticamente** por texto (`->`, `[OK]`, `>=`) y el script **avisa** de cualquier carácter que no pueda dibujar (por ejemplo, los emojis): quítalos del informe.

**Opción C · Desde un editor de documentos**
Abre `docs/informe.md` en la vista previa de VS Code (`Ctrl+Shift+V`), copia el contenido a Word o Google Docs, ajusta y *Archivo → Descargar → PDF*.

## 6. Revisión antes de entregar

Abre el PDF **de principio a fin** y comprueba:

- [ ] Se ven **todas** las imágenes y se leen.
- [ ] Las **tablas** no están cortadas ni mezcladas.
- [ ] No hay caracteres raros ni cuadrados donde debería haber texto.
- [ ] Cada captura tiene identificador, pie y una explicación.
- [ ] Están los informes incorporados (apartado 4).
- [ ] La URL del repositorio es la correcta y **funciona** para tu docente.
- [ ] El nombre del fichero sigue el formato pedido y pesa menos de **20 MB** (si pesa más, reduce o recorta las capturas).
- [ ] El PDF está **también** en `docs/` y lo has subido a Git.

## 7. Qué se valora

Que el PDF **demuestre que has entendido**: explicar por qué un error ocurría, por qué una prueba falla o qué aporta cada tipo de prueba vale más que muchas capturas sin comentario. Consulta `rubrica.md`.
