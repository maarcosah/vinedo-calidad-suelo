# Guía de imágenes con Pillow (Parte D)

Hasta ahora has leído y escrito **datos estructurados** (CSV y SQLite). En esta parte trabajas con **datos no estructurados**: imágenes. Es la lectura y escritura de ficheros típica de la preparación de datos en visión por computador: abrir, convertir, redimensionar, guardar y convertir en arrays de NumPy.

**Escenario:** cada lectura de sensores va acompañada de una «foto» de la muestra de suelo. Aquí las fotos son **sintéticas** (el color depende de la humedad y la materia orgánica: más húmedo → más oscuro), así que todos trabajáis con las mismas.

**Tiempo estimado:** 30 min · **Código:** `calidad_suelo/imagenes.py`

---

## 1. Pillow en 2 minutos

| Quiero… | Código |
|---|---|
| Abrir una imagen | `imagen = Image.open("foto.png")` |
| Ver tamaño y modo | `imagen.size` → `(ancho, alto)`; `imagen.mode` → `"RGB"`, `"L"`… |
| Convertir a RGB | `imagen = imagen.convert("RGB")` |
| Redimensionar (devuelve **otra** imagen) | `pequena = imagen.resize((128, 128))` |
| Guardar (el formato sale de la extensión) | `pequena.save("foto_128.png")` |
| Crear una imagen en blanco | `Image.new("RGB", (200, 100), "white")` |
| Pegar una imagen sobre otra | `lienzo.paste(celda, (x, y))` |
| De imagen a array de NumPy | `np.asarray(imagen)` → forma `(alto, ancho, 3)` |
| De array a imagen | `Image.fromarray(array_uint8)` |

⚠️ **Dos trampas clásicas**

- `imagen.size` es `(ancho, alto)`, pero un array de NumPy tiene forma `(alto, ancho, canales)`. **Están al revés.**
- `Image.open` es **perezoso**: no lee todo el fichero hasta que lo necesita. Por eso se usa `with Image.open(...) as imagen:` y se hace `.convert(...)` antes de salir del bloque.

## 2. Lo que ya está hecho

| Función | Qué hace |
|---|---|
| `generar_imagen_muestra(humedad, materia_organica, tamano, semilla)` | Crea una foto sintética de suelo |
| `guardar_muestras(df, carpeta, tamano, formato)` | Guarda una imagen por fila del DataFrame (`png` o `jpg`) |
| `cargar_imagen(ruta)` | Abre, convierte a RGB y cierra el fichero |
| `imagen_a_array(imagen)` | Imagen → array `float32` en [0, 1] |
| `extraer_rasgos_carpeta(carpeta)` | Rasgos de todas las imágenes de una carpeta → DataFrame |
| `main()` | Línea de comandos: genera imágenes, un mosaico y `rasgos.csv` |

## 3. Lo que implementas (3 funciones)

Están en `calidad_suelo/imagenes.py` con `raise NotImplementedError`. Lee el docstring de cada una: dice qué debe devolver y qué errores lanzar.

### IMG-1 · `redimensionar(imagen, tamano)`
Devuelve una **copia** con el tamaño pedido. Si el ancho o el alto no son positivos, lanza `ValueError` con un mensaje que contenga la palabra *«positivos»*.

### IMG-2 · `rasgos_imagen(imagen)`
Devuelve un diccionario con la media de cada canal y el **brillo**:

```python
{"r_medio": ..., "g_medio": ..., "b_medio": ..., "brillo": ...}   # todo con 2 decimales
```

- Convierte a RGB y pasa a un array de NumPy (`float`).
- La media de cada canal: `pixeles[..., 0].mean()`, `pixeles[..., 1]`, `pixeles[..., 2]`.
- `brillo = 0.299·R + 0.587·G + 0.114·B` usando las **medias**.

### IMG-3 · `crear_mosaico(rutas, columnas, tamano)`
Une varias imágenes en una «hoja de contactos».

- Si `rutas` está vacía o `columnas < 1` → `ValueError`.
- El lienzo mide `(columnas·ancho, filas·alto)`, con `filas = ceil(len(rutas) / columnas)`.
- Cada imagen se carga, se redimensiona a `tamano` y se pega en `((posicion % columnas)·ancho, (posicion // columnas)·alto)`.

### ¿Cómo sé que he terminado?

Las pruebas te lo dicen (esto es trabajar con un ciclo de pruebas):

```bash
python -m pytest tests/unitarios/test_imagenes.py tests/unitarios/test_propiedades.py tests/unitarios/test_snapshot.py -q
python -m pytest --doctest-modules calidad_suelo/imagenes.py -q
```

Mientras haya funciones sin implementar, fallarán las pruebas de imágenes. Cuando pasen todas, has terminado.

## 4. Genera y observa

```bash
python -m calidad_suelo.datos.generador --n-registros 2000 --semilla 42
python -m calidad_suelo.imagenes --datos datos/suelo_vinedo.csv --max 48
```

Se crea `datos/imagenes/` con 48 imágenes `muestra_#####.png`, un `mosaico.png` y un `rasgos.csv`. Ábrelos en VS Code.

📸 **D1:** el `mosaico.png`. 📸 **D2:** `rasgos.csv` abierto. 📸 **D3:** las pruebas de imágenes en verde.

## 5. Análisis (para el informe)

1. **Brillo y humedad.** Une los rasgos con los datos y calcula la correlación:
   ```python
   import pandas as pd
   from calidad_suelo.datos.repositorio import RepositorioLecturas
   from calidad_suelo.imagenes import extraer_rasgos_carpeta
   from calidad_suelo.preprocesado import filtrar_valores_imposibles

   df = filtrar_valores_imposibles(RepositorioLecturas("datos/suelo_vinedo.csv").cargar()).dropna()
   m = df.merge(extraer_rasgos_carpeta("datos/imagenes"), on="registro_id")
   print(m[["brillo", "humedad_pct", "materia_organica_pct"]].corr().round(2))
   ```
   ¿Qué signo tiene la correlación con cada variable? ¿Por qué?
2. **PNG frente a JPG.** Genera las mismas imágenes con `--formato jpg` en otra carpeta. Compara el **tamaño medio en disco** y el **brillo medio**. ¿Qué has ganado y qué has perdido? ¿Cuándo usarías cada formato en un proyecto de IA?
3. **`Image.open` y `with`.** ¿Qué pasaría si `cargar_imagen` devolviera `Image.open(ruta)` directamente sin `with` ni `.convert`? (*Pista: ficheros abiertos y modo de la imagen.*)
4. **Tamaño común.** ¿Por qué los modelos suelen necesitar que todas las imágenes tengan el mismo tamaño? ¿Qué pasa con la proporción de una imagen si la fuerzas a 64×64?

## 6. Ampliación opcional

Añade el `brillo` como una **columna más** del modelo y compara el R² con y sin ella. Ten cuidado al interpretar el resultado: estas imágenes son sintéticas y se generan **a partir de** la humedad y la materia orgánica, así que el modelo no está aprendiendo nada nuevo de ellas. Con fotos reales sí podría. Explícalo en el informe.
