"""Ejercicios de depuración avanzada (Parte C2 del enunciado).

Los datos son **deterministas** (sin aleatoriedad): todo el mundo ve los mismos
valores. Lanza cada ejercicio con la configuración «Ejercicios de depuración» de
VS Code (te pregunta el número) o desde la terminal::

    python ejercicios/practica_depurador.py --ejercicio 1

Lee antes ``guias/guia_depurador.md``: explica qué herramienta usar en cada ejercicio.
"""

from __future__ import annotations

import argparse


# ---------------------------------------------------------------------------
# Datos de ejemplo
# ---------------------------------------------------------------------------
def lecturas_de_ejemplo(n: int = 120) -> list[dict]:
    """Genera ``n`` lecturas siempre iguales (6 parcelas: P01 ... P06)."""
    return [
        {
            "id": i,
            "parcela_id": f"P{(i % 6) + 1:02d}",
            "humedad_pct": round(14 + (i * 7) % 23 + (i % 5) * 0.5, 1),
            "ph": round(6.5 + ((i * 3) % 11) / 10, 1),
        }
        for i in range(n)
    ]


def filas_en_texto(n: int = 120) -> list[dict]:
    """Lecturas tal y como llegan de un fichero: todo es texto y hay filas rotas."""
    filas = [{**lectura, "humedad_pct": str(lectura["humedad_pct"])} for lectura in lecturas_de_ejemplo(n)]
    filas[37]["humedad_pct"] = "N/D"
    filas[63]["humedad_pct"] = ""
    filas[88]["humedad_pct"] = "N/D"
    return filas


# ---------------------------------------------------------------------------
# Ejercicio 1 · Avance paso a paso y parada por número de iteración
# ---------------------------------------------------------------------------
def _redondear(valor: float) -> float:
    return round(valor, 2)


def calcular_deficit(humedad: float, umbral: float = 22.0) -> float:
    """Puntos de humedad que faltan para llegar al umbral (0 si ya lo supera)."""
    return _redondear(max(0.0, umbral - humedad))


def litros_acumulados(lecturas: list[dict], litros_por_punto: float = 12.5) -> float:
    """Litros de riego necesarios para llevar todas las lecturas hasta el umbral."""
    acumulado = 0.0
    for i, lectura in enumerate(lecturas):
        deficit = calcular_deficit(lectura["humedad_pct"])
        acumulado += deficit * litros_por_punto
    return round(acumulado, 2)


# ---------------------------------------------------------------------------
# Ejercicio 2 · Parada por valor en un diccionario o una lista
# ---------------------------------------------------------------------------
def resumen_por_parcela(lecturas: list[dict]) -> dict[str, dict]:
    """Cuenta lecturas, suma humedad y lista las alertas (humedad < 16) de cada parcela."""
    resumen: dict[str, dict] = {}
    for lectura in lecturas:
        parcela = lectura["parcela_id"]
        if parcela not in resumen:
            # Un diccionario (y una lista) NUEVOS por parcela: antes todas compartían el mismo objeto
            resumen[parcela] = {"n": 0, "suma_humedad": 0.0, "alertas": []}
        datos = resumen[parcela]
        datos["n"] += 1
        datos["suma_humedad"] += lectura["humedad_pct"]
        if lectura["humedad_pct"] < 16:
            datos["alertas"].append(lectura["id"])
    return resumen


# ---------------------------------------------------------------------------
# Ejercicio 3 · Parada por longitud o por estado
# ---------------------------------------------------------------------------
def agrupar_en_ventanas(lecturas: list[dict], tamano: int = 10, ventana_actual: list | None = None) -> list[float]:
    """Calcula la humedad media de cada ventana consecutiva de ``tamano`` lecturas."""
    # El valor por defecto se evalúa UNA vez al definir la función: una lista [] se compartiría
    # entre llamadas. Con None se crea una lista nueva en cada llamada.
    if ventana_actual is None:
        ventana_actual = []
    medias = []
    for i, lectura in enumerate(lecturas):
        ventana_actual.append(lectura["humedad_pct"])
        if len(ventana_actual) == tamano:
            medias.append(round(sum(ventana_actual) / tamano, 2))
            ventana_actual.clear()
    return medias


# ---------------------------------------------------------------------------
# Ejercicio 4 · Parada en excepciones y puntos de registro (logpoints)
# ---------------------------------------------------------------------------
def a_float(texto: str) -> float:
    """Convierte un texto a número (lanza ``ValueError`` si no se puede)."""
    return float(texto)


def convertir_lecturas(filas: list[dict]) -> tuple[list[dict], list[int]]:
    """Convierte la humedad de texto a número; devuelve (válidas, ids rechazados)."""
    validas: list[dict] = []
    rechazadas: list[int] = []
    for i, fila in enumerate(filas):
        try:
            humedad = a_float(fila["humedad_pct"])
        except ValueError:
            rechazadas.append(fila["id"])  # fila rota: se registra y se sigue con las demás
            continue
        validas.append({**fila, "humedad_pct": humedad})
    return validas, rechazadas


# ---------------------------------------------------------------------------
# Programa principal con autocomprobaciones
# ---------------------------------------------------------------------------
def comprobar(descripcion: str, condicion: bool) -> None:
    """Muestra ✅ o ❌ según se cumpla la condición."""
    print(f"  {'✅' if condicion else '❌'} {descripcion}")


def ejercicio_1() -> None:
    print("Ejercicio 1 · Litros acumulados")
    total = litros_acumulados(lecturas_de_ejemplo())
    print(f"  Litros totales: {total}")


def ejercicio_2() -> None:
    print("Ejercicio 2 · Resumen por parcela")
    resumen = resumen_por_parcela(lecturas_de_ejemplo())
    for parcela, datos in sorted(resumen.items()):
        print(f"  {parcela}: n={datos['n']} alertas={len(datos['alertas'])}")
    comprobar("Cada parcela tiene 20 lecturas", all(d["n"] == 20 for d in resumen.values()))
    comprobar("Las parcelas no comparten diccionario", len({id(d) for d in resumen.values()}) == 6)


def ejercicio_3() -> None:
    print("Ejercicio 3 · Ventanas de humedad")
    lecturas = lecturas_de_ejemplo()
    agrupar_en_ventanas(lecturas[:25])
    segunda = agrupar_en_ventanas(lecturas[:30])
    esperado = [round(sum(l["humedad_pct"] for l in lecturas[k:k + 10]) / 10, 2) for k in (0, 10, 20)]
    print(f"  Segunda llamada: {segunda}")
    comprobar("La segunda llamada no arrastra datos de la primera", segunda == esperado)


def ejercicio_4() -> None:
    print("Ejercicio 4 · Conversión de lecturas")
    validas, rechazadas = convertir_lecturas(filas_en_texto())
    print(f"  Válidas: {len(validas)} · Rechazadas: {rechazadas}")
    comprobar("Se rechazan exactamente 3 filas", rechazadas == [37, 63, 88])


EJERCICIOS = {1: ejercicio_1, 2: ejercicio_2, 3: ejercicio_3, 4: ejercicio_4}


def main() -> None:
    """Ejecuta un ejercicio (o todos si no se indica ninguno)."""
    parser = argparse.ArgumentParser(description="Ejercicios de depuración avanzada")
    parser.add_argument("--ejercicio", type=int, choices=EJERCICIOS, help="1, 2, 3 o 4 (por defecto, todos)")
    a = parser.parse_args()
    for numero in [a.ejercicio] if a.ejercicio else EJERCICIOS:
        EJERCICIOS[numero]()
        print()


if __name__ == "__main__":
    main()
