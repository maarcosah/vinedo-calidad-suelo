# language: es
Característica: Validación del formulario de estimación
  Para no dar estimaciones basadas en datos absurdos
  Como persona que usa la aplicación web
  Quiero que se rechacen los valores fuera de rango o que no sean números

  Escenario: Un formulario correcto no da error
    Dado un formulario con todos los campos válidos
    Cuando valido la entrada
    Entonces no hay error

  Esquema del escenario: Un campo fuera de rango se rechaza
    Dado un formulario con <campo> igual a <valor>
    Cuando valido la entrada
    Entonces el error menciona <etiqueta>

    Ejemplos:
      | campo       | valor | etiqueta     |
      | ph          | 20    | pH           |
      | humedad_pct | -5    | Humedad (%)  |
      | altitud_m   | 5000  | Altitud (m)  |

  Escenario: Un texto en un campo numérico se rechaza
    Dado un formulario con ph igual a abc
    Cuando valido la entrada
    Entonces el error menciona deber ser un número
