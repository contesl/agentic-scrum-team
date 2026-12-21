# Research: Motor de ceremonias y Backlog Refinement

Decisiones técnicas de la spec 003. Las que vienen de `docs/entradas-specs/003-ceremonia-plan.md`
se marcan **(entrada)**; el resto las decide este plan.

## R1. Sin dependencias nuevas (entrada)

- **Decision**: el motor usa lo que ya está: `a2a-sdk` (vía `agente.cliente_a2a.enviar`), `mcp`
  (vía `agente.herramientas.conectar_tablero`), `pyyaml` y `asyncio`.
- **Rationale**: todo lo que necesita una ceremonia (mandar mensajes, leer el tablero, leer YAML,
  escribir archivos) ya existe en las specs 001 y 002.
- **Alternatives considered**: un framework de orquestación multiagente (LangGraph, AutoGen):
  agrega dependencias y reemplazaría el A2A propio de cada agente, contra el principio I.
  `jsonschema` para validar la agenda: no hace falta; la validación a mano da mensajes en español,
  como la de `roles/`.

## R2. El motor vive en el proceso del SM y es determinístico (entrada)

- **Decision**: `ceremonia/` corre dentro del proceso del SM. Solo un agente cuyo `agente.yaml`
  tenga `facilita: [<ceremonia>, ...]` acepta facilitar; los demás rechazan el pedido con un error
  claro (FR-004). El motor recorre la agenda, da los turnos, aplica el timebox, lee el tablero y
  escribe el acta **sin usar el modelo**. El modelo del SM interviene solo cuando el SM habla como
  participante (p. ej. criterio 10 del DoR) y en el cierre.
- **Rationale**: principio III: el proceso es fijo y repetible (SC-002); las decisiones las toman
  los agentes dentro de cada paso.
- **Alternatives considered**: que el modelo del SM decida a quién darle la palabra: no es
  repetible y gasta cuota. Un proceso "facilitador" aparte: rompe "cada rol es un agente" y
  agrega un séptimo proceso.

## R3. Disparo asincrónico: el SM responde enseguida (entrada)

- **Decision**: el comando manda al SM un mensaje A2A con metadata `{"facilitar": "<nombre>"}` (y
  `"stories": N` si se indicó). El SM valida (agenda, ceremonia en curso, participantes
  levantados), genera el id, crea la carpeta del acta, arranca la ceremonia como tarea `asyncio`
  en su propio event loop y responde con el id y la carpeta. Errores de validación: error A2A
  `InvalidParams` con el motivo en español (como en la spec 002).
- **Rationale**: una ceremonia dura decenas de minutos; un pedido A2A abierto todo ese tiempo
  depende de timeouts del cliente y no deja interrumpir limpio.
- **Alternatives considered**: streaming A2A de eventos de avance: la spec 002 declara
  `streaming=False` y agregarlo cambia el servidor; leer el acta da lo mismo sin tocar el
  protocolo. Pedido sincrónico con timeout largo: frágil.

## R4. Avance e interrupción (entrada)

- **Decision**: el comando muestra el avance leyendo `actas/<id>/acta.json` cada segundo e
  imprimiendo los turnos nuevos, hasta que `fin.como_termino` deja de ser `en_curso`. Ctrl+C en el
  comando deja de seguir pero no detiene la ceremonia (lo avisa con el comando para detenerla).
  `equipo ceremonia --detener` manda al SM `{"detener_ceremonia": true}`: el SM cancela la tarea,
  que en su `finally` completa el acta como `interrumpida` (motivo: "detenida por el usuario").
  Detener el equipo (Ctrl+C en la terminal del lanzador o `equipo detener`) cierra el SM: su
  apagado ordenado cancela la tarea y el `finally` completa el acta (motivo: "se detuvo el SM").
  Una excepción no prevista dentro del motor también termina en `interrumpida`, con el motivo.
- Si el SM muere sin llegar al `finally` (cierre forzado por el lanzador), el acta queda con
  `en_curso` y todo lo hecho hasta el último turno. **Al arrancar**, el facilitador recorre
  `actas/*/acta.json` y marca como `interrumpida` toda acta con `como_termino: en_curso`, con
  motivo `el SM se cerró sin terminar` y `fin` = el momento del último turno (o el `inicio` si no
  hubo turnos); reescribe `acta.json` y `acta.md` con la misma escritura atómica (R7). Como hay
  una sola ceremonia a la vez y todavía no arrancó ninguna, cualquier `en_curso` es de una corrida
  muerta. El comando, si mientras sigue el acta el SM deja de responder, lo informa y termina con
  código 1.
- **Rationale**: cumple US5-5 / FR-024 sin una pieza nueva: el acta ya está escrita hasta el último
  evento (R7).
- **Alternatives considered**: que Ctrl+C del comando detenga la ceremonia: el comando es solo un
  observador; cerrarlo por error tiraría una corrida larga.

## R5. Turnos por A2A con conversación por agente y por ceremonia (entrada)

- **Decision**: cada turno es `enviar(url_agente, texto, conversacion="<id>/<agente>", metadata=
  {"ceremonia": id, "remitente": "sm"}, tiempo=TIEMPO_MAXIMO_TURNO)`. También los turnos del SM:
  el facilitador se manda el mensaje a sí mismo, igual que a los demás (un solo camino, el SM
  atiende pedidos concurrentes). Como la memoria del agente (spec 002) es por conversación, cada
  agente recuerda lo que vio en pasos anteriores de esa ceremonia; el turno lleva solo el paso, lo
  que se espera, la story en curso y **lo dicho en el paso desde su último turno** (contrato en
  `contracts/a2a-ceremonia.md`). Si la conversación crece, la spec 002 ya recorta lo más antiguo.
- **Rationale**: reduce tokens por pedido (cuota de Gemini) sin perder el hilo.
- **Alternatives considered**: mandar la conversación completa en cada turno: crece cuadrático en
  tokens. Una conversación única para todos: la memoria es por agente, no compartida.

## R6. Pasar, sin respuesta y falla (entrada)

- **Decision**: el texto del turno pide responder exactamente `Paso.` si no hay nada que agregar.
  El motor lo reconoce con `^\s*paso\s*\.?\s*$` (sin importar mayúsculas). Resultados de un turno:
  `hablo`, `paso`, `sin_respuesta` (`ErrorConsulta` de tipo `tiempo` o `no_disponible`) y `falla`
  (tipo `error`). Un texto vacío cuenta como `paso`. Los rechazos del tablero no son un resultado
  del turno: el agente los recibe y sigue; el acta los toma del historial (R9).
- **Rationale**: un marcador fijo es salida estructurada mínima y fácil de validar.
- **Alternatives considered**: pedir JSON en cada turno: complica lo que dicen los agentes y los
  modelos chicos lo rompen seguido.

## R7. Acta escrita a medida que avanza (entrada)

- **Decision**: el motor mantiene en memoria el estado de la corrida (dataclass, ver data-model) y,
  después de cada evento (turno, cierre de paso, cierre de story, fin), reescribe `acta.json` y
  `acta.md` de forma atómica: escribe `*.tmp` y hace `os.replace`. En Windows `os.replace` puede
  fallar si el comando tiene el archivo abierto en ese instante: se reintenta hasta 5 veces con
  0,1 s de espera; el comando lee con `utf-8` y, si el JSON está a medio leer o el archivo
  bloqueado, reintenta en la próxima vuelta. Antes de escribir, todo texto pasa por el mismo
  `ocultar` del registro de la spec 002 (`Entorno.secretos`).
- **Rationale**: una interrupción deja un acta válida con lo hecho (FR-024). Reescribir es barato:
  una corrida tiene a lo sumo 60 turnos.
- **Alternatives considered**: un archivo de eventos append-only y armar el acta al final: si el SM
  muere, queda sin Markdown legible.

## R8. Ronda independiente y regla de estimación (entrada + decisión)

- **Decision**: el motor manda el turno a todos los participantes del paso **a la vez**
  (`asyncio.gather`), con el mismo texto y sin lo que dijeron los otros en esa ronda. Cada uno
  responde con una línea `Estimación: <n>` y una justificación breve. El motor extrae `<n>` con
  `^\s*estimaci[oó]n\s*:\s*(\d+)` (multilínea, sin importar mayúsculas) y lo valida contra
  `tablero.reglas.STORY_POINTS` (1, 2, 3, 5, 8, 13, 21). Sin número válido: `sin_estimacion`, queda
  en el acta y no cuenta. Al terminar la ronda se muestran todas (se agregan a lo dicho del paso
  en el orden de la agenda).
- **Divergencia**: la distancia entre la menor y la mayor estimación válidas, en posiciones de la
  escala, es mayor que 2 (p. ej. 2 y 8: posiciones 1 y 4). Si diverge: una vuelta de discusión
  (los mismos participantes, en orden) y una sola re-estimación.
- **Valor final**: sin divergencia, el más votado; si hay empate, el mayor. Si tras la
  re-estimación sigue la divergencia, el mayor y se anota la diferencia (asumido en la spec). Sin
  ninguna estimación válida: no hay valor final.
- **Registro**: el valor final lo registra **el primer participante del paso que sea del Dev Team
  con `estimar_story` en su `agente.yaml`** (en la agenda del Refinement, Dev Ana), en un turno
  propio de tipo `registro` cuyo texto pide registrar ese valor. El motor no escribe en el tablero.
  Si no lo registra, el acta lo muestra (el resultado sale del tablero).
- **Rationale**: principios II y III; regla determinística y documentada.
- **Alternatives considered**: promedio redondeado a la escala: se descarta, porque el planning poker no promedia estimaciones.
  Que el motor llame a `estimar_story` como `sm`: el SM no tiene ese permiso y violaría el
  principio II.

## R9. Lectura del tablero, criterios de entrada y salida (entrada)

- **Decision**: el facilitador abre `conectar_tablero(url, "sm", ceremonia=id)` y usa solo
  herramientas de lectura: `listar_stories` (estado `Prioritized` y `Refining`; las une y ordena
  por prioridad y luego por número de id, como el tablero), `ver_story` (estado, story points,
  DoR por criterio) y `ver_historial(ceremonia=id)` (aceptados y rechazados).
- **Candidatas**: se leen al arrancar (criterio de entrada) y otra vez al terminar el paso de
  ajuste: lo que cambió el equipo en el tablero durante el ajuste (p. ej. el PO quitó una story)
  manda. Se toman las primeras `max_stories`; las demás van al acta como "no tratadas".
- **Resultado por story** (FR-020): al cerrar cada story y al final de la ceremonia, `ver_story`
  da estado final, story points y DoR; los criterios faltantes son los del 1 al 10 no cumplidos o
  sin registrar. Los cambios del tablero salen de `ver_historial` al final (y en el `finally`, si
  el tablero responde).
- **Rationale**: lo reportado sale del tablero, nunca de lo que dicen los agentes.
- **Alternatives considered**: leer la base SQLite directo: viola el principio I.

## R10. Timebox (entrada + decisión)

- **Decision**: los límites viven en la agenda (son proceso): `max_turnos` por paso (para una
  discusión se expresa en vueltas, `max_vueltas`, y el motor lo convierte a turnos), `max_turnos`
  del bloque por story, `max_stories` y `max_turnos` de la ceremonia. `--stories N` solo puede
  achicar `max_stories`.
- **Conteo**: todo turno cuenta (hablar, pasar, sin respuesta, falla, registro, cada respuesta de
  una ronda independiente). El cierre siempre se ejecuta: el motor **reserva un turno** para él,
  así una corrida nunca supera `max_turnos` (SC-003). Al alcanzar un límite se cierra lo que
  corresponde y se registra lo pendiente: pasos y stories no hechos, con el motivo.
- **Ronda independiente y límites**: como se pide a todos a la vez, una ronda se hace solo si
  entran **todos** sus turnos (y, si es de estimación, el turno de registro) en lo que queda del
  límite de la story y de la ceremonia, descontado el turno reservado para el cierre. Si no
  entran, el paso no se ejecuta y queda con `termino_por` `limite_story` o `limite_ceremonia`.
  La misma regla vale para la re-estimación. Así nunca se pide una ronda a medias.
- **Valores por defecto** (`ceremonias/refinement.yaml`): ceremonia 60 turnos y 3 stories;
  discusiones de 2 vueltas (aclaración y ajuste), 1 vuelta (dependencias y DoR); 40 turnos por
  story. Con 6 participantes y al menos una vuelta por discusión, un bloque de story usa como
  mínimo 6 (aclaración) + 4 + 1 (estimación y registro) + 6 (dependencias) + 5 (DoR) + 1 (Ready)
  = 23 turnos; si la estimación diverge, 8 más (discusión y re-estimación) = 31; con una segunda
  vuelta de aclaración, 37. **Corrección durante la implementación**: el valor inicial de 30
  turnos por story no alcanzaba para una story con divergencia; se subió a 40. Con `--stories 1`
  un Refinement usa entre 31 y 45 turnos (presentación 1, ajuste 6 a 12, cierre 1) y entra en 60.
- **Rationale**: preguntas abiertas de la entrada (adoptadas en la spec) y cuota gratuita.

## R11. Tiempo de espera por turno (entrada)

- **Decision**: `TIEMPO_MAXIMO_TURNO` en `.env`, segundos, por defecto 600, mayor que 0. Cubre un
  turno con varias llamadas al modelo y los reintentos por límite de uso de la spec 002. Pasado
  ese tiempo, el turno queda `sin_respuesta` y se sigue.
- **Rationale**: FR-015; sin esto un agente colgado congela la ceremonia.

## R12. Cambios aditivos en la spec 002

- **Decision**:
  - `roles/<rol>/agente.yaml`: campo opcional `facilita` (lista de nombres de ceremonia). Se valida
    que cada nombre tenga `ceremonias/<nombre>.yaml`.
  - `agente/servidor_a2a.py`: `Pedido` suma `facilitar: str | None`, `stories: int | None` y
    `detener_ceremonia: bool`, leídos de la metadata (inválidos → `InvalidParams`).
  - `agente/__main__.py`: si `config.facilita` no está vacío, `procesar` se envuelve con el
    facilitador; si un pedido trae `facilitar` o `detener_ceremonia` y el agente no facilita, se
    rechaza: "Solo el Scrum Master facilita ceremonias." (FR-004).
  - `agente/entorno.py`: `TIEMPO_MAXIMO_TURNO` y `MAX_CARACTERES_CONOCIMIENTO`.
  - `equipo/__main__.py`: subcomando `ceremonia`.
- **Rationale**: ningún comportamiento de la spec 002 cambia sin la metadata nueva; sus tests
  siguen en verde.

## R13. Tests

- **Decision**: con el proveedor falso, en capas:
  1. `test_agenda.py`: la agenda real es válida; cada tipo de error (FR-009) da su mensaje.
  2. `test_motor.py`: el motor con `hablar` y `leer_tablero` simulados (funciones con guion, sin
     red): cada tipo de paso, orden fijo, cierre por vuelta sin aportes, pasar, sin respuesta,
     falla, cada límite, reserva del cierre, divergencia y valor final, candidatas vacías, repetir
     dos veces da lo mismo (SC-002).
  3. `test_acta.py`: contenido de las dos versiones, enmascarado de secretos, interrupción a mitad.
  4. `test_ceremonia_comando.py`: comando (ceremonia inexistente, SM caído, agente faltante, en
     curso, `--detener`, `--stories`), rechazo por un agente sin `facilita`.
  5. `test_ceremonia_punta_a_punta.py`: tablero real + seis agentes en hilos con
     `tests/guiones/refinement.yaml`, Refinement de 1 story: acta completa, estado final y DoR
     iguales al tablero, historial filtrado por la ceremonia.
  6. `test_conocimiento.py`: tamaño por rol bajo el límite y sin términos del dominio.
- Un test verifica que `ceremonia/` no importe `tablero.almacen*` ni `tablero.servicio`.
- **Rationale**: principio VI nivel a; cada FR con al menos un test.

## R14. Conocimiento de proceso y su tamaño (entrada)

- **Decision**: hoy la spec 002 lee todos los `.md`/`.txt` de `roles/<rol>/conocimiento/` y los
  agrega a las instrucciones de sistema, en cada pedido al modelo. Se agregan por rol:
  `definition-of-ready.md` (10 criterios y dueños; `docs/diseno.md` §5 y `tablero.reglas.DUENOS_DOR`),
  `formato-user-story.md` y estados con quién mueve cada uno (`docs/user-stories-y-estados.md`), y
  `refinement-<rol>.md` (lo que se espera de ese rol). Límite: `MAX_CARACTERES_CONOCIMIENTO` en
  `.env`, por defecto 12000 caracteres (unos 4000 tokens) sumando todos los documentos de un rol; si
  se supera, el agente no arranca y el mensaje dice el rol, el total y el límite.
- **Rationale**: FR-029/FR-030; el conocimiento viaja en cada pedido y pesa en la cuota.

## R15. Cuota del plan gratuito de Gemini (entrada)

- **Decision**: el quickstart documenta la cuenta: un turno usa entre 1 y 3 pedidos al modelo (uno
  más por cada vuelta de herramientas), más los de las consultas entre agentes. Un bloque de story
  típico (20 turnos) usa unos 40 a 60 pedidos; un Refinement de 1 story con presentación, ajuste y
  cierre, unos 60 a 90. Los seis agentes comparten la cuota del proyecto de Google AI Studio; los
  límites por minuto los absorben los reintentos de la spec 002. Los límites vigentes se verifican
  en AI Studio (cambian seguido); con `--stories 1` un ensayo entra en la cuota diaria de un
  modelo Flash gratuito.
- `MAX_LLAMADAS_HERRAMIENTAS=10` alcanza para el turno más cargado (un Dev registrando los
  criterios 1 a 4, 6 y 9: `ver_story` + 6 `registrar_dor` = 7): no se cambia el valor por defecto.
  El texto del paso DoR le pide a cada uno registrar solo sus criterios.

## R16. Quién pasa la story a Ready

- **Decision**: el paso "Ready" es una exposición del SM: si la story cumple los
  10 criterios del DoR y tiene story points, el SM la pasa con `cambiar_estado`; si no, dice qué
  falta. El tablero también le permite esa transición al Dev Team (TA, QE, Dev), pero la agenda no
  le da ese paso: si un Dev la pasa antes, en otro paso, el tablero lo acepta o lo rechaza según
  sus reglas y queda en el historial y en el acta.
- **Rationale**: un solo responsable hace el paso determinístico y gasta un turno, no una vuelta.
  El SM verifica el DoR (criterio 10 del DoR) y la decisión del equipo ya
  quedó registrada criterio por criterio en el paso anterior.
- **Alternatives considered**: una discusión SM + Dev Team: hasta 5 turnos más por story para una
  sola llamada al tablero, y dos agentes podrían intentar la misma transición.

## R17. Ronda independiente sin consultas (pedido del usuario durante la implementación)

- **Decision**: los turnos de una ronda independiente (la estimación y su re-estimación) llevan en
  la metadata A2A `"sin_consultas": true`. El agente lo lee en `leer_pedido` (`Pedido.sin_consultas`)
  y, solo para ese mensaje, no le ofrece al modelo las herramientas `consultar_*`; si el modelo pide
  una igual, no se ejecuta. El texto del turno dice "Podés usar tus herramientas del tablero", sin
  mencionar consultas. Las demás herramientas (el tablero) siguen disponibles.
- **Rationale**: en una ronda independiente nadie tiene que conocer la respuesta de otro antes de
  dar la suya. Sin esto, un agente podía consultar a otro su estimación por A2A y romper el planning
  poker. Lo garantiza el sistema, no el texto del turno (como el principio II con los permisos).
- **Alternatives considered**: pedirlo solo en el texto del turno: depende de que el modelo
  obedezca. Rechazar en el agente consultado las consultas que llegan durante una ronda: obliga a
  saber qué está pasando en la ceremonia desde cada agente.

