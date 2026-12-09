# language: es
Característica: Redimensionar las fotos de las muestras de suelo
  Para que todas las fotos puedan entrar en un mismo modelo
  Como persona que prepara los datos de imagen
  Quiero obtener una copia de cada foto con el tamaño que indique

  Antecedentes:
    Dado una foto de 32 por 32 píxeles

  # Plan de pruebas (informe 6.1) · redimensionar · casos NORMAL y LÍMITE
  Esquema del escenario: La copia tiene el tamaño pedido
    Cuando la redimensiono a <ancho> por <alto>
    Entonces la copia mide <ancho> por <alto>
    Y la foto original sigue midiendo 32 por 32

    Ejemplos:
      | ancho | alto |
      | 64    | 64   |
      | 100   | 20   |
      | 1     | 1    |

  # Plan de pruebas (informe 6.1) · redimensionar · casos de ERROR
  Esquema del escenario: Un tamaño no positivo se rechaza
    Cuando la redimensiono a <ancho> por <alto>
    Entonces se produce un ValueError que menciona «positivos»

    Ejemplos:
      | ancho | alto |
      | 0     | 5    |
      | 5     | 0    |
      | -3    | 4    |
