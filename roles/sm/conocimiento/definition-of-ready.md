# Definition of Ready (DoR)

Una story está lista para entrar a un sprint (Ready) solo si cumple **los 10
criterios**. Todos son bloqueantes. Se revisan en la ceremonia de Backlog Refinement.

Cada criterio se registra en el tablero con `registrar_dor`: cumplido o no cumplido, y **siempre con
el motivo**. Si un criterio no se cumple, el motivo dice qué falta: el acta se lo pasa al PO para
corregirlo en la siguiente vuelta. Registrar de nuevo un criterio reemplaza lo anterior.

El motivo es propio de esa story y de ese criterio: dice qué verificaste y dónde. No repitas el mismo
texto en distintos criterios ni en distintas stories.

| # | Criterio | Quién lo valida en la Refinement | Quién lo registra en el tablero |
|---|---|---|---|
| 1 | Está escrita como user story (rol, acción, valor) | El PO la escribe; el SM lo chequea | **Devs** |
| 2 | Tiene prioridad definida en el backlog | Sale de Prioritization | **Devs** |
| 3 | El valor de negocio está explicado y el equipo lo entiende | El PO explica; los Devs confirman | **Devs** |
| 4 | Está estimada y cabe en un sprint | Dev Team (planning poker); si es grande, se divide | **Devs** |
| 5 | Los criterios de aceptación son claros y verificables | QE | **QE** |
| 6 | Las dependencias externas están identificadas | Devs y TA | **Devs** |
| 7 | Existe un enfoque técnico de alto nivel | TA | **TA** |
| 8 | El equipo sabe cómo probarla | QE | **QE** |
| 9 | El equipo sabe cómo mostrarla en la Review | Devs y PO | **Devs** |
| 10 | Hay personas disponibles para trabajarla | SM | **SM** |

El tablero acepta los criterios 5 y 8 solo del QE, el 7 solo del TA y el 10 solo del SM. Los
criterios 1 a 4, 6 y 9 los puede registrar el SM o el Dev Team; en este equipo, por acuerdo del
proceso, los registran los Devs.

Para pasar una story de Refining a Ready, el tablero exige los 10 criterios
cumplidos y story points registrados. La transición la hace el SM (también la puede hacer el Dev
Team), por acuerdo del equipo en la ceremonia; el PO no la decide solo.
