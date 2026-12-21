# Contrato: `ceremonias/cadena.yaml`

Configuración fija de la cadena (principio III). La valida el SM al arrancar y el comando antes de
pedir la cadena. Solo proceso: nada del dominio (principio IV).

## Formato

```yaml
nombre: cadena
objetivo: >-
  Preparar un sprint desde una Feature: fundamentos técnicos, stories, prioridad, refinamiento en
  dos vueltas y Sprint Planning.
parametros:
  max_stories_nuevas: 6        # por corrida de Story Writing
  integrantes_ejecucion: 4     # Dev Ana, Dev Bruno, QE y TA
  puntos_por_integrante: 8     # sin historia previa
  reserva: 25                  # porcentaje, de 20 a 25
  duracion_sprint_dias: 14
  umbral_compuerta: 90         # cumplida si el porcentaje en Ready es MAYOR
  max_fallidos_seguidos: 6     # turnos seguidos sin respuesta o con falla → se corta
eslabones:
  - {ceremonia: fundamentos, vuelta: 1}
  - {ceremonia: story-writing, vuelta: 1}
  - {ceremonia: prioritization, vuelta: 1}
  - {ceremonia: refinement, vuelta: 1, max_turnos: 140, max_stories: 4}
  - {ceremonia: story-writing, vuelta: 2}
  - {ceremonia: prioritization, vuelta: 2}
  - {ceremonia: refinement, vuelta: 2, max_turnos: 140, max_stories: 4}
  - {ceremonia: planning, vuelta: 1}
```

El orden de `eslabones` es el orden de ejecución; el primero es el 0 (Fundamentos).

## Validación

Se juntan todos los problemas y se informan juntos (como las agendas). Ejemplos de mensajes:

| Problema | Mensaje |
| --- | --- |
| Archivo inexistente | `No existe ceremonias/cadena.yaml.` |
| YAML mal formado | `El archivo ceremonias/cadena.yaml está mal formado: <detalle>` |
| Falta un parámetro | `ceremonias/cadena.yaml, parametros: falta 'reserva'.` |
| Entero inválido | `ceremonias/cadena.yaml, parametros: 'puntos_por_integrante' tiene que ser un número entero, 1 o más.` |
| Reserva fuera de rango | `ceremonias/cadena.yaml, parametros: 'reserva' tiene que estar entre 20 y 25.` |
| Umbral fuera de rango | `ceremonias/cadena.yaml, parametros: 'umbral_compuerta' tiene que estar entre 0 y 100.` |
| Capacity 0 | `ceremonias/cadena.yaml, parametros: la capacity da 0; revisá integrantes, puntos y reserva.` |
| Sin eslabones | `ceremonias/cadena.yaml: falta 'eslabones'.` |
| Eslabón sin agenda | `ceremonias/cadena.yaml, eslabón 3: la ceremonia 'refinamiento' no existe. Ceremonias disponibles: …` |
| Agenda inválida | los mensajes de contracts/agenda.md, con el eslabón |
| Vuelta inválida | `ceremonias/cadena.yaml, eslabón 4: 'vuelta' tiene que ser 1 o 2.` |
| Límite inválido | `ceremonias/cadena.yaml, eslabón 3: 'max_turnos' tiene que ser un número entero, 2 o más.` |
| `max_stories` sin por_story | `ceremonias/cadena.yaml, eslabón 1: 'max_stories' solo va en una ceremonia con un paso por_story.` |
| Último no es Planning | `ceremonias/cadena.yaml: el último eslabón tiene que ser 'planning'.` |
| SM no facilita | `ceremonias/cadena.yaml, eslabón 2: roles/sm/agente.yaml no tiene 'facilita: [prioritization]'.` |

`cadena` es un nombre reservado: no es una ceremonia. `listar_ceremonias` no la incluye y
`equipo ceremonia cadena` (o la metadata `facilitar: cadena`) se rechaza con:
`'cadena' no es una ceremonia. Para la cadena: uv run python -m equipo cadena iniciar --requerimientos <archivo>`

`--stories N` del comando (≥ 1) achica `max_stories_nuevas` y el `max_stories` de cada eslabón para
esa corrida; queda guardado en `cadena.json`.
