Motor de ceremonias: el Scrum Master facilita una ceremonia siguiendo una agenda fija, los agentes participan por turnos y queda un acta. Primera ceremonia: Backlog Refinement.

## Contexto y objetivo
Scrum Agéntico es un equipo de seis agentes de IA (Scrum Master, Product Owner, Tech Architect, Quality Engineer, Dev Ana y Dev Bruno). La spec 001 construyó el **tablero** (servidor MCP que hace cumplir las reglas del proceso). La spec 002 construyó el **programa de agente**: cada agente es un proceso con servidor A2A, piensa con un modelo y usa el tablero y las consultas a otros agentes como herramientas.

Hoy los agentes responden mensajes sueltos. Esta spec agrega **ceremonias**: alguien convoca al equipo, sigue una agenda, da la palabra por turnos, corta cuando se termina el tiempo y deja constancia de lo que pasó. Es el paso que convierte a seis agentes en un equipo que trabaja solo.

Según la constitución:
- La **agenda** de cada ceremonia es un dato fijo en `ceremonias/<ceremonia>.yaml`, definido según `docs/diseno.md`. El SM la sigue y no saltea pasos (principio III).
- **Dentro de cada paso, cada agente decide** qué decir: puede preguntar, objetar, estimar distinto o negarse.
- El **timebox** se expresa como cantidad máxima de turnos por paso y por ceremonia.
- Cada ceremonia deja un **acta** en `actas/<AAAA-MM-DD_HH-MM-SS>_<ceremonia>/` (principio V).

La primera ceremonia es el **Backlog Refinement**, porque es donde el equipo colabora de verdad: aclarar criterios, estimar, registrar el DoR y mover stories a Ready. Las demás ceremonias de la cadena (Fundamentos técnicos, Story Writing, Prioritization y Sprint Planning) y la cadena completa son la spec 004.

Usuarios:
- El **usuario humano**, que dispara la ceremonia, mira la terminal y lee el acta.
- Los **agentes**, que participan.

## Historia 1 (P1): disparar una ceremonia
Como usuario, quiero arrancar una ceremonia con un solo comando, para que el equipo trabaje solo.

- Un comando le pide al SM que facilite una ceremonia por su nombre (por ejemplo `refinement`). El equipo tiene que estar levantado.
- El SM genera el identificador de la ceremonia (`AAAA-MM-DD_HH-MM-SS_<ceremonia>`) y lo usa en todos los mensajes, así todo lo que pasa queda asociado a esa ceremonia en el historial del tablero.
- El comando muestra el avance y, al terminar, la carpeta del acta.
- Si la ceremonia no existe, o si el equipo no está levantado, el comando lo dice y no hace nada.
- Solo el SM facilita ceremonias.

## Historia 2 (P1): la agenda como dato fijo
Como usuario, quiero que la agenda de cada ceremonia esté en un archivo, para ajustarla sin tocar código.

- `ceremonias/refinement.yaml` describe la ceremonia: objetivo, participantes (según la RACI), criterios de entrada y de salida, pasos en orden y timebox.
- Cada paso tiene: un nombre, un responsable, los participantes, qué se espera (texto para los agentes), el tipo de paso y su límite de turnos.
- Tipos de paso (el motor no depende de la ceremonia, solo de estos tipos):
  - **Exposición**: el responsable habla una vez (por ejemplo, el PO presenta las candidatas).
  - **Discusión**: los participantes hablan por turnos, en un orden fijo, hasta que en una vuelta completa nadie agrega nada, o hasta el límite de turnos.
  - **Ronda independiente**: todos responden a la vez sin ver lo que dijeron los demás, y después se muestran todas las respuestas (es el planning poker).
  - **Por story**: repite un grupo de pasos para cada story candidata, con su propio límite de turnos por story.
  - **Cierre**: el SM resume las decisiones y lo pendiente.
- Al arrancar, el motor valida el archivo (pasos, tipos, participantes y responsables existentes, límites válidos). Si algo está mal, no arranca y dice qué corregir.

## Historia 3 (P1): el SM facilita y los agentes participan por turnos
Como equipo, queremos que el SM dé la palabra y que cada agente vea lo que se dijo antes, para que haya una conversación de verdad.

- En cada turno, el SM le manda al agente (por A2A, con la ceremonia) el paso actual, lo que se espera y lo que se dijo hasta ahora en ese paso.
- El agente responde lo que decida, y puede usar sus herramientas del tablero y consultar a otros como en la spec 002. También puede **pasar** (no agregar nada).
- Las reglas del tablero siguen mandando: si un agente intenta algo que su rol no puede hacer, el tablero lo rechaza y eso queda en el acta.
- El SM no saltea pasos ni cambia su orden. Dentro de un paso, el orden de los turnos es fijo (el de la agenda), así la ceremonia es repetible.
- Si un agente no responde o falla, el SM lo anota, sigue con el siguiente y lo registra en el acta.

## Historia 4 (P1): timebox y criterios de entrada y salida
Como equipo, queremos que la ceremonia tenga límites, para que no se extienda sin fin ni gaste la cuota del modelo.

- Hay límites configurables: turnos por paso, turnos por story, cantidad máxima de stories por ceremonia y turnos totales por ceremonia.
- Al alcanzar un límite, el SM cierra el paso (o la story, o la ceremonia) y registra lo pendiente.
- **Criterio de entrada** del Refinement: que haya stories en Prioritized o en Refining. Si no hay ninguna, el SM no arranca la discusión y deja un acta que lo explica.
- **Criterio de salida**: cada story discutida queda en Ready (si cumple el DoR) o sigue en Refining con los criterios faltantes anotados. El SM los toma del tablero, no de lo que dicen los agentes.

## Historia 5 (P1): el acta
Como usuario, quiero un acta de cada ceremonia, para entender qué pasó sin leer los logs.

- Cada ceremonia deja una carpeta `actas/<id>/` con:
  - la **conversación completa**: paso por paso, quién dijo qué y en qué turno, incluidas las veces que alguien pasó, no respondió o fue rechazado por el tablero;
  - las **decisiones** y lo **pendiente**, resumidos por el SM al cierre;
  - el **resultado del DoR por story** y el estado final de cada story, tomados del tablero;
  - los **cambios hechos en el tablero** durante la ceremonia (el historial filtrado por la ceremonia, aceptados y rechazados);
  - los datos de la corrida: ceremonia, inicio y fin, proveedor y modelo, límites usados y si terminó completa, por timebox o interrumpida.
- El acta es legible en un editor de texto (Markdown) y también se guarda en un formato que se pueda procesar después (para la validación de la spec 005 y la comparación del experimento).
- El acta no contiene secretos.
- Si la ceremonia se interrumpe (Ctrl+C o falla), igual queda un acta con lo que se llegó a hacer, marcada como interrumpida.

## Historia 6 (P1): la agenda del Backlog Refinement
Como equipo, queremos una agenda de Refinement fiel al proceso, para que los agentes trabajen como un equipo real.

- Sale de material de referencia de Scrum, la RACI y el DoR:
  1. El PO presenta las stories candidatas (exposición).
  2. El equipo ajusta el conjunto de candidatas (discusión breve).
  3. Por cada story (por story):
     - el PO aclara la story y los criterios de aceptación; el equipo pregunta (discusión);
     - el Dev Team estima en story points (ronda independiente, planning poker); si hay mucha diferencia, se discute y se vuelve a estimar una vez;
     - dependencias, riesgos y action items (discusión; se registran en el tablero);
     - cada dueño registra sus criterios del DoR (el QE el 5 y el 8, el TA el 7, el SM el 10; los demás, el SM o el Dev Team);
     - si cumple el DoR y tiene story points, el SM o el Dev Team la pasan a Ready.
  4. Cierre del SM: decisiones, stories que quedaron en Ready y lo que falta para las demás.
- Participantes según la RACI: PO, SM, TA, QE, Dev Ana y Dev Bruno.
- Los textos de la agenda describen solo el proceso, sin nada del dominio de la Feature (sala limpia).

## Historia 7 (P2): conocimiento de proceso para los roles
Como equipo, queremos que cada agente conozca el proceso que le toca, para que participe bien.

- Se agregan a `roles/<rol>/conocimiento/` documentos de proceso: el DoR con sus 10 criterios y sus dueños, el formato de user story y lo que se espera de cada rol en el Refinement.
- Solo proceso, sin pistas del dominio (sala limpia). Se cuida el tamaño, porque todo va en cada pedido al modelo.

## Fuera de alcance
- Las demás ceremonias y la cadena completa: spec 004.
- La comparación del experimento y la validación de los agentes: spec 005.
- Que el usuario participe en la ceremonia como stakeholder (AG-UI, spec 007).
- Ceremonias en paralelo: una a la vez.

## Preguntas abiertas
- **¿Quién resume el cierre?** Propuesta: el modelo del SM, porque es su rol; las decisiones sobre el estado de las stories salen siempre del tablero, no del resumen.
- **Orden de los turnos en una discusión:** propuesta: el de la agenda, fijo, para que sea repetible; el SM no elige quién habla.
- **Límites por defecto** (pensando en la cuota gratuita de Gemini): propuesta: 2 vueltas por discusión, 3 stories por ceremonia como máximo y 60 turnos por ceremonia.
- **Estimación divergente:** propuesta: si las estimaciones difieren en más de dos valores de la escala (por ejemplo 2 y 8), se discute una vuelta y se vuelve a estimar una sola vez; si siguen distintas, el SM anota la diferencia y queda la mayor, como hacen muchos equipos.
