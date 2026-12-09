# language: es
Característica: Media aritmética de las lecturas de un sensor
  Para resumir muchas lecturas de un sensor con un único número
  Como analista de datos de la cooperativa
  Quiero calcular su media y que una lista vacía se rechace con un error claro

  # Plan de pruebas (informe 6.1) · media · caso NORMAL
  Escenario: Media de una lista de valores típicos
    Dado la lista de valores 7, 8, 9
    Cuando calculo la media
    Entonces el resultado es 8

  # Plan de pruebas (informe 6.1) · media · casos LÍMITE
  Esquema del escenario: Casos límite de la media
    Dado la lista de valores <valores>
    Cuando calculo la media
    Entonces el resultado es <media>

    Ejemplos:
      | valores  | media |
      | 10       | 10    |
      | 1, 2     | 1.5   |
      | 0.1, 0.2 | 0.15  |
      | -5, 5    | 0     |
      | -3, -6   | -4.5  |

  # Plan de pruebas (informe 6.1) · media · caso de ERROR
  Escenario: Una lista vacía se rechaza con un error
    Dado una lista vacía
    Cuando calculo la media
    Entonces se produce un ValueError que menciona «vacía»
