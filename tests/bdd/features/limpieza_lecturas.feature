# language: es
Característica: Limpieza de lecturas de sensores
  Para que el modelo no aprenda de los fallos de los sensores
  Como analista de datos
  Quiero eliminar las lecturas con valores físicamente imposibles

  Antecedentes:
    Dado un conjunto de 4 lecturas con humedades 20, -1, 105 y 30

  Escenario: Se eliminan las humedades imposibles
    Cuando filtro los valores imposibles
    Entonces quedan 2 lecturas
    Y las humedades que quedan son 20 y 30

  Escenario: Los valores nulos se conservan
    Dado la primera lectura sin humedad
    Cuando filtro los valores imposibles
    Entonces quedan 2 lecturas

  Esquema del escenario: Fronteras del rango de humedad
    Dado una única lectura con humedad <humedad>
    Cuando filtro los valores imposibles
    Entonces quedan <quedan> lecturas

    Ejemplos:
      | humedad | quedan |
      | -0.01   | 0      |
      | 0       | 1      |
      | 100     | 1      |
      | 100.01  | 0      |
