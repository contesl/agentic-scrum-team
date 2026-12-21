Tablero del equipo: servidor MCP con almacenamiento local.

## Contexto y objetivo
Scrum Agéntico es un equipo de seis agentes de IA (Scrum Master, Product Owner, Tech Architect, Quality Engineer y dos Developers) que preparan el backlog de un producto. El **tablero** es donde viven las Features y las User Stories que el equipo crea, refina y planifica. Es la primera pieza del sistema: todas las ceremonias leen y escriben ahí.

Según la constitución, los agentes acceden al tablero **solo por MCP**, y el tablero **hace cumplir las reglas del proceso**: quién puede mover cada estado y quién puede cambiar cada campo. Las reglas de estados y el formato de las stories están en `docs/user-stories-y-estados.md`.

En esta etapa el tablero guarda los datos en una base local (archivo). Más adelante se reemplazará por Jira manteniendo las mismas herramientas, así que las herramientas no deben depender de cómo se guardan los datos.

Usuarios del tablero:
- Los **agentes**, cada uno con su rol: PO, SM, TA, QE, Dev. Los roles TA, QE y Dev forman el **Dev Team**.
- El **usuario humano**, que prepara el tablero (carga la Feature, reinicia) y lo inspecciona.

## Historia 1 (P1): cargar la Feature de entrada
Como usuario, quiero cargar en el tablero la Feature con la que va a trabajar el equipo, para que el PO pueda escribir stories a partir de ella.

- La Feature tiene: título, descripción (el texto completo de la entrada, en Markdown) y prioridad.
- Se carga desde un archivo Markdown (por ejemplo `experimento/spec-001-entrada.md`) con un comando de línea de comandos. El título es la primera línea del archivo.
- Los agentes pueden leer las Features, pero no crearlas, editarlas ni borrarlas.

## Historia 2 (P1): crear user stories
Como Product Owner, quiero crear user stories vinculadas a una Feature, para empezar el backlog del equipo.

- Solo el rol PO puede crear stories. Una story nueva queda en estado **Draft**.
- Campos obligatorios al crear: **título**, **descripción** y **criterios de aceptación** (texto). Sin alguno de ellos, no se crea y se devuelve un error que dice qué falta.
- Campos opcionales al crear: tipo (**Business** o **Enabler**), **información sensible** (sí/no).
- Cada story pertenece a una Feature y recibe un identificador legible y único (por ejemplo `US-1`, `US-2`).

## Historia 3 (P1): consultar el tablero
Como agente de cualquier rol, quiero ver las stories y su detalle, para trabajar con información actualizada.

- Listar stories, con filtros combinables por estado, Feature y sprint, ordenadas por prioridad.
- Ver el detalle de una story: todos sus campos, su estado, el resultado del DoR por criterio y su historial de cambios.
- Ver el resumen del tablero: cantidad de stories por estado.
- Todos los roles pueden consultar.

## Historia 4 (P1): mover stories de estado según el rol
Como equipo, queremos que el tablero solo permita los cambios de estado que nuestro proceso le permite a cada rol, para que las reglas se cumplan aunque un agente se equivoque.

Transiciones permitidas (ver `docs/user-stories-y-estados.md`):

| Desde | Hacia | Quién |
|---|---|---|
| Draft | Prioritized | PO |
| Prioritized | Refining | PO |
| Refining | Ready | SM o Dev Team, solo si los 10 criterios del DoR están registrados como cumplidos |
| Ready | Committed | Dev Team, solo si la story tiene story points y está asignada a un sprint |
| Committed | Building | Dev |
| Building | To Test | Dev |
| To Test | Testing | QE |
| Testing | Verified | QE |
| Testing | Building | QE (falló el testing) |
| Verified | Done | PO |
| cualquiera (salvo Done) | Dropped | PO |

- Cualquier otra transición, o una permitida pero pedida por otro rol, MUST rechazarse sin cambiar nada, con un error claro que diga qué se intentó, desde qué estado y por qué no se permite.
- Si falta una condición (DoR incompleto, sin story points, sin sprint), el error MUST decir cuál.
- ¿Una story que no cumple el DoR puede entrar al sprint si el equipo confía en llegar al DoD (regla de la Sprint Planning)? Si es así, ¿cómo se registra esa excepción? [NEEDS CLARIFICATION]

## Historia 5 (P1): completar campos según el rol
Como equipo, queremos que cada rol pueda completar los campos que le corresponden, para que el tablero refleje lo que se decide en cada ceremonia.

| Campo | Quién puede cambiarlo |
|---|---|
| Título, descripción, criterios de aceptación, tipo, información sensible | PO |
| Prioridad (1-Critical, 2-High, 3-Medium, 4-Low, 5-Very Low; por defecto 3) | PO |
| Story points (1, 2, 3, 5, 8, 13, 21) | Dev Team |
| Riesgo (1-High, 2-Medium, 3-Low) | Dev Team |
| Resultado del DoR: por cada uno de los 10 criterios, cumplido / no cumplido y un motivo | SM o Dev Team |
| Sprint | SM o Dev Team |
| Asignada a (un agente) | Dev Team (cada uno se asigna a sí mismo) |
| Bloqueada (sí/no, con motivo) | Cualquier rol del Dev Team o el SM |

- Un cambio de un rol no autorizado MUST rechazarse con un error claro.
- Los valores fuera de los permitidos MUST rechazarse.
- ¿El PO puede cambiar la descripción o los criterios de aceptación de una story que ya está en Ready o más adelante? Si cambia, ¿vuelve a Refining? [NEEDS CLARIFICATION]

## Historia 6 (P2): registrar riesgos, dependencias y action items
Como equipo, queremos registrar los riesgos, dependencias y action items que surgen en la Refinement y la Planning, vinculados a una story.

- Cada registro tiene: tipo (riesgo, dependencia, action item), descripción, responsable (un rol o agente) y estado (abierto / cerrado).
- Cualquier rol puede crearlos y cerrarlos.

## Historia 7 (P2): sprints
Como Scrum Master, quiero crear el sprint y ver cuánto se comprometió, para facilitar la Sprint Planning.

- Un sprint tiene nombre, fecha de inicio, fecha de fin y capacity (story points), y opcionalmente un Sprint Goal.
- Solo el SM puede crear sprints y cargar su capacity y su Sprint Goal.
- Ver un sprint muestra sus stories y la suma de sus story points comparada con la capacity. El tablero no impide superar la capacity: lo controla el SM en la ceremonia.

## Historia 8 (P1): historial y trazabilidad
Como usuario, quiero que cada cambio quede registrado, para entender después qué hizo cada agente y armar las actas.

- Cada cambio (creación, cambio de estado, cambio de campo, registro de DoR, riesgos) MUST quedar en el historial con: qué story, qué cambió (antes → después), qué agente y rol, cuándo, y en qué ceremonia si se indica.
- Los pedidos rechazados también MUST quedar registrados, con el motivo.

## Historia 9 (P2): preparar y guardar el tablero
Como usuario, quiero reiniciar el tablero y guardar una copia, para correr el experimento varias veces desde cero.

- Un comando reinicia el tablero (lo deja vacío) y otro guarda una copia con fecha y hora, para adjuntar a las actas.

## Reglas generales
- **Identidad del que llama**: el tablero sabe qué agente y qué rol hace cada pedido. Esa identidad se fija en la configuración de cada agente; MUST NOT poder elegirla el modelo en cada llamada (un agente no puede hacerse pasar por otro rol).
- Todos los mensajes de confirmación y de error, en español y entendibles por un agente.
- Los nombres de los estados, en inglés, exactamente como en `docs/user-stories-y-estados.md`.
- El tablero se usa desde el servidor MCP; los comandos de línea de comandos son solo para el usuario humano (cargar la Feature, reiniciar, guardar copia, ver el resumen).

## Fuera de alcance
- Jira (spec posterior).
- Los agentes, A2A, las ceremonias y el cálculo de la capacity (specs posteriores).
- Tareas (sub-tasks) de las stories.
- Interfaz gráfica.
- Más de una Feature cargada a la vez no es necesario, pero no debe impedirse.
