# Formato de user story y estados

## Campos requeridos

Una story nueva tiene solo estos campos: **título**, **estado**, **descripción** y **criterios de
aceptación**. El resto se completa después.

- **Descripción**: "Como <rol>, quiero <actividad>, para <valor de negocio>", más la información
  adicional que sirva. Quién (una persona, dispositivo o sistema), qué hace y por qué le sirve.
- **Criterios de aceptación**: escenarios con título y la forma "Dado / Cuando / Entonces". En
  términos de negocio, entendibles por alguien no técnico. Describen el resultado esperado, no
  instrucciones técnicas, y dicen qué necesita el PO para aceptar la story.
- Una buena story cumple **INVEST**: independiente, negociable, valiosa, estimable, chica y
  testeable. Si es demasiado grande, se divide.

## Campos que se completan después

| Campo | Valores | Cuándo y quién |
|---|---|---|
| Prioridad | 1-Critical a 5-Very Low (por defecto 3) | Prioritization, PO |
| Tipo | Business o Enabler | Story Writing, PO |
| Información sensible | sí o no | Story Writing, PO (con el TA) |
| Story points | 1, 2, 3, 5, 8, 13 o 21 | Refinement, Dev Team (planning poker, incluye al QE) |
| Riesgo | 1-High, 2-Medium, 3-Low | Refinement, Dev Team |
| Sprint | un sprint | Sprint Planning |

## Estados y quién los mueve

| Transición | Quién | Cuándo |
|---|---|---|
| → Draft | PO | Story Writing: se crea con los campos requeridos |
| Draft → Prioritized | PO | Prioritization: está alineada a la Feature |
| Prioritized → Refining | PO | Al empezar la Refinement: todavía no cumple el DoR |
| Refining → Ready | SM o Dev Team, por acuerdo en la ceremonia | Cumple el DoR y tiene story points |
| Ready → Committed | Dev Team, en la Sprint Planning | El equipo la toma para el sprint |
| cualquier estado → Dropped | PO | Ya no es valiosa |

Una story que termina la Refinement sin cumplir el DoR **queda en Refining** y entra
directamente a la siguiente Refinement. El equipo toma trabajo de lo que está listo (pull); el PO
no empuja stories al sprint.

El Dev Team son los Devs, el QE y el TA. El PO y el SM no estiman.
