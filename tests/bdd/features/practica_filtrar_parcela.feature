# language: es
Característica: Consultar las lecturas de una parcela
  Para decidir dónde regar o fertilizar
  Como técnica de campo de la cooperativa
  Quiero ver solo las lecturas de la parcela que me interesa

  Antecedentes:
    Dado un fichero CSV con 3 lecturas de P01, 2 de P02 y 1 de P03

  # Plan de pruebas (informe 6.1) · filtrar_por_parcela · caso NORMAL
  Escenario: Se obtienen solo las lecturas de una parcela existente
    Cuando consulto la parcela P02
    Entonces obtengo 2 lecturas
    Y todas son de la parcela P02

  # Plan de pruebas (informe 6.1) · filtrar_por_parcela · casos LÍMITE
  Esquema del escenario: Número de lecturas de cada parcela
    Cuando consulto la parcela <parcela>
    Entonces obtengo <n> lecturas

    Ejemplos:
      | parcela | n |
      | P01     | 3 |
      | P03     | 1 |
      | p01     | 0 |

  # Plan de pruebas (informe 6.1) · filtrar_por_parcela · caso de ERROR (dato inexistente)
  Escenario: Una parcela inexistente devuelve un resultado vacío
    Cuando consulto la parcela P99
    Entonces obtengo un resultado vacío con las mismas columnas
