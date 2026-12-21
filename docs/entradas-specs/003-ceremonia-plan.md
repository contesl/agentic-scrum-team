# Decisiones técnicas para el plan de la spec 003 (motor de ceremonias)

Usar junto con la constitución (1.1.0) y la spec. Donde algo no esté decidido acá, el plan lo decide y lo justifica en research.md.

## Dónde vive el motor
- Paquete nuevo `ceremonia/` (motor, agenda, acta). Corre **dentro del proceso del SM**: el SM es el único que facilita (`facilita: [refinement]` en `roles/sm/agente.yaml`; otro rol que reciba el pedido lo rechaza).
- El motor es **código determinístico** (el "harness" del principio III): recorre la agenda, da los turnos, aplica el timebox, lee el tablero y escribe el acta. El modelo del SM se usa solo cuando el SM habla como participante (por ejemplo, el criterio 10 del DoR) y para el resumen del cierre.
- Sin dependencias nuevas.

## Disparo y avance
- `uv run python -m equipo ceremonia <nombre> [--stories N]` manda al SM un mensaje A2A con metadata `{"facilitar": "<nombre>"}`.
- El SM valida, genera el id de la ceremonia, **arranca la ceremonia en segundo plano y responde enseguida** con el id y la carpeta del acta (una ceremonia puede durar decenas de minutos; no conviene un pedido A2A abierto todo ese tiempo).
- El comando muestra el avance leyendo el acta a medida que se escribe, hasta que el acta dice que terminó (completa, por timebox o interrumpida). Ctrl+C en el comando no detiene la ceremonia; `equipo ceremonia --detener` (o detener el equipo) la interrumpe y deja el acta marcada.
- Una ceremonia a la vez: si hay una en curso, el SM rechaza otra.

## Turnos
- Cada turno es un mensaje A2A del SM al agente, con metadata `ceremonia` (como en la spec 002) y `remitente: sm`.
- **Conversación por agente y por ceremonia** (`contextId` = `<id_ceremonia>/<agente>`): el agente recuerda los pasos anteriores de esa ceremonia sin que se le reenvíe todo. En cada turno se le manda solo: el paso, qué se espera, la story en curso y lo dicho en ese paso desde su último turno.
- **Pasar**: las instrucciones del turno dicen que, si no tiene nada que agregar, responda exactamente `Paso.`; el motor lo reconoce (sin importar mayúsculas, espacios ni punto final).
- Un agente que no responde dentro de `TIEMPO_MAXIMO_TURNO` (nuevo en `.env`), o que falla, queda registrado como "sin respuesta" y se sigue.

## Ronda independiente (planning poker)
- El motor les pide a todos los estimadores a la vez (en paralelo) que respondan con una línea `Estimación: <n>` y una justificación breve, sin mostrarles lo que dijeron los otros.
- **Salida estructurada validada** (principio III): el motor extrae el número y lo valida contra la escala del tablero (1, 2, 3, 5, 8, 13, 21). Una respuesta sin número válido cuenta como "sin estimación" y queda en el acta.
- Regla de divergencia de la spec. El valor final lo registra en el tablero **un agente del Dev Team** (el primero de la agenda) con `estimar_story`, a pedido del SM: el motor no escribe en el tablero en nombre de nadie.

## Criterios de entrada y salida
- El motor lee el tablero por MCP como `sm` (las mismas herramientas de lectura que cualquier rol): candidatas por estado y prioridad, estado final, DoR y el historial filtrado por la ceremonia.
- Lo que se reporta como resultado (estado, DoR, cambios) sale **siempre del tablero**, nunca de lo que dicen los agentes.

## Agenda
- `ceremonias/refinement.yaml`, validada al arrancar el SM y antes de cada ceremonia (esquema simple con mensajes en español, como la configuración de los roles).
- Los límites (vueltas por discusión, turnos por story, stories por ceremonia, turnos por ceremonia) van en la agenda, porque son parte del proceso. Se pueden achicar desde el comando (`--stories N`) para los ensayos.

## Acta
- `actas/<id>/acta.md` (legible) y `actas/<id>/acta.json` (para procesar después).
- Se escribe **a medida que avanza** (cada evento se agrega al terminar el turno), así una interrupción o una falla dejan un acta parcial. Al final, o en el `finally`, se completan las secciones del tablero y el estado.
- Mismo enmascarado de secretos que el registro de la spec 002.
- `actas/` va al `.gitignore` (son resultados de corridas, no código).

## Conocimiento de los roles
- Archivos Markdown en `roles/<rol>/conocimiento/`: el DoR (10 criterios y sus dueños), el formato de user story, quién mueve cada estado y lo que se espera de cada rol en el Refinement. Se escriben a partir de `docs/user-stories-y-estados.md` y `docs/diseno.md`. Solo proceso (sala limpia).
- Verificar cómo los carga hoy el programa de agente (spec 002) y fijar un límite de tamaño total por rol, con error claro al arrancar si se supera.

## Cuota del plan gratuito de Gemini
- Cada turno usa varios pedidos al modelo y los seis agentes comparten la cuota del proyecto. Los límites por defecto tienen que permitir un Refinement de 1 story en un ensayo. El plan estima cuántos pedidos al modelo usa un Refinement típico (por story) y lo documenta en el quickstart.
- Revisar si `MAX_LLAMADAS_HERRAMIENTAS=10` alcanza para un turno de registro del DoR.

## Tests (principio VI, nivel a)
- Todos con el modelo falso. Por capa: validación de la agenda; motor con participantes simulados (sin A2A: una función que responde según un guion), cubriendo cada tipo de paso, pasar, sin respuesta, timebox, divergencia de estimaciones y criterios de entrada; escritura del acta (incluida la interrupción a mitad); punta a punta con el tablero real y los agentes del equipo con guiones (una ceremonia completa de 1 story).
- Los tests de las specs 001 y 002 siguen en verde.

## Prueba final (la corre el usuario)
- Script `scripts/recorrido_ceremonia.py`: guarda una copia del tablero, lo reinicia, carga una Feature de prueba propia (no la del experimento), le pide al PO que cree y apruebe 2 stories, dispara el Refinement con `--stories 1`, muestra el avance y al final el resumen: acta creada con todos los pasos, al menos un criterio del DoR registrado, cada story discutida en Ready o en Refining con lo faltante, sin secretos en el acta.
- Con Gemini (proveedor compatible). Claude Code no la ejecuta.
