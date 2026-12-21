Programa genérico de agente: cada rol como un agente A2A independiente, conectado al tablero por MCP.

## Contexto y objetivo
Scrum Agéntico es un equipo de seis agentes de IA (Scrum Master, Product Owner, Tech Architect, Quality Engineer y dos Developers: Dev Ana y Dev Bruno) que preparan el backlog de un producto. La spec 001 construyó el **tablero**: un servidor MCP que guarda Features y stories y hace cumplir las reglas del proceso, identificando a quien llama por el encabezado `X-Agente`.

Esta spec construye **el programa de agente**: un único programa que, según su configuración, se convierte en cualquiera de los seis agentes. Cada agente corre como un **proceso propio**, expone un **servidor A2A** con su Agent Card, piensa con un **modelo de lenguaje** y actúa con dos tipos de herramientas:
- las del **tablero** (por MCP), limitadas a las que su rol tiene permitidas;
- **consultar a otro agente** (por A2A), limitadas a los agentes que su configuración le permite consultar.

Es la base de las ceremonias: en la spec 003 el Scrum Master va a usar este mismo programa para facilitar una ceremonia. Esta spec **no** implementa ceremonias, agendas ni actas.

Usuarios:
- Los **agentes**, que se hablan entre sí.
- El **usuario humano**, que levanta el equipo, le manda mensajes a un agente y mira lo que hace.

## Historia 1 (P1): configurar un rol sin programar
Como usuario, quiero que cada rol sea una carpeta de configuración, para agregar o ajustar un rol sin tocar código.

- Cada rol tiene una carpeta `roles/<rol>/` con:
  - `instrucciones.md`: quién es el rol y cómo trabaja (texto para el modelo).
  - `conocimiento/`: documentos de proceso que el agente puede consultar (puede estar vacía).
  - `agente.yaml`: datos de la Agent Card (nombre, descripción, skills), las herramientas del tablero que el rol puede usar y los agentes a los que puede consultar.
- Los dos Developers comparten la carpeta `roles/dev/`, pero cada uno tiene **su propia personalidad**: Dev Ana es rápida y optimista (tiende a estimar bajo, propone soluciones simples); Dev Bruno es cauteloso (estima más alto, pregunta por casos borde, dependencias y riesgos). La personalidad es configuración de cada agente, no código.
- Al arrancar, el programa valida la configuración y, si algo está mal (archivo faltante, herramienta que el tablero no tiene, agente consultable que no existe), no arranca y dice qué falta.
- En esta spec las instrucciones de cada rol son **básicas**: describen el rol y sus responsabilidades según el proceso, sin pistas del dominio del producto (sala limpia). Las versiones completas se escriben y ajustan en specs posteriores.

## Historia 2 (P1): un agente atiende mensajes por A2A
Como usuario, quiero levantar un agente y mandarle un mensaje, para verificar que responde según su rol.

- Un agente se levanta con un comando, indicando cuál es (por ejemplo `po` o `dev-ana`). Su id, nombre y rol salen de `config/equipo.yaml`, el mismo archivo que usa el tablero.
- Cada agente escucha en su propio puerto. Los puertos de todos los agentes y del tablero están en un único archivo de configuración.
- Publica su **Agent Card** (protocolo A2A) con su nombre, descripción y skills.
- Recibe un mensaje de texto, lo procesa con el modelo (usando sus herramientas si hace falta) y devuelve una respuesta de texto.
- Un mensaje inválido o un error interno se responde con un error claro en español, sin que el agente se caiga.

## Historia 3 (P1): usar el tablero solo con las herramientas del rol
Como equipo, queremos que cada agente vea solo las herramientas del tablero que su rol puede usar, para que el modelo no intente lo que no le corresponde.

- El agente se conecta al tablero por MCP y le ofrece al modelo **solo** las herramientas listadas en su `agente.yaml`.
- Cada pedido al tablero lleva el encabezado `X-Agente` con el id del agente. **El modelo no puede elegir ni cambiar ese valor.**
- Si el tablero rechaza un pedido, el agente le pasa al modelo el mensaje de rechazo tal cual, para que el modelo corrija o explique, y sigue funcionando.
- Aunque `agente.yaml` permita una herramienta, las reglas del tablero siguen mandando (doble control).

## Historia 4 (P1): consultar a otro agente
Como agente, quiero poder preguntarle algo a otro agente del equipo, para colaborar (por ejemplo, el QE le pregunta al PO por un criterio de aceptación).

- Las consultas a otros agentes se le ofrecen al modelo como herramientas (por ejemplo `consultar_po(pregunta)`), con una descripción que dice a quién consulta y cuándo conviene usarla.
- Solo aparecen las consultas a los agentes listados en `agente.yaml`.
- La consulta viaja por A2A al otro agente, que la procesa con su propio modelo y sus propias herramientas, y la respuesta vuelve como resultado de la herramienta.
- Para evitar cadenas infinitas (A consulta a B, que consulta a A…), hay un **límite de profundidad** de consultas encadenadas, configurable. Al alcanzarlo, la herramienta de consulta devuelve un error que lo explica.
- Si el agente consultado no responde, la herramienta devuelve un error claro y el agente que preguntó sigue.

## Historia 5 (P1): la ceremonia viaja con el mensaje
Como equipo, queremos que todo lo que se hace a raíz de un mensaje quede asociado a la misma ceremonia, para que el historial del tablero se pueda filtrar por ceremonia.

- Un mensaje A2A puede traer el identificador de la ceremonia en curso (formato `AAAA-MM-DD_HH-MM-SS_<ceremonia>`).
- Si lo trae, el agente lo manda en el encabezado `X-Ceremonia` en cada pedido al tablero y lo propaga en cada consulta a otro agente.
- Si no lo trae, los pedidos van sin ceremonia.

## Historia 6 (P1): proveedor de modelo configurable
Como usuario, quiero elegir con qué modelo piensan los agentes, para probar gratis y con resultados repetibles, y usar Claude cuando importa la calidad.

- El proveedor y el modelo se eligen en `.env`, no en el código:
  - **Falso**: respuestas predefinidas (incluidas llamadas a herramientas), para los tests del software. Repetible, rápido y sin costo.
  - **Ollama** con un modelo local (por defecto `qwen3:8b`), con modo de razonamiento y tamaño de contexto configurables. Para ensayos sin costo.
  - **Claude** (API de Anthropic), con la API key en `.env`.
- Hay límites configurables por mensaje: cantidad máxima de llamadas a herramientas y de tokens por respuesta. Al alcanzar el límite, el agente responde con lo que tiene y avisa que lo cortó.
- `.env.example` lista todas las variables sin valores. La API key nunca aparece en logs ni en respuestas.

## Historia 7 (P2): levantar y detener el equipo
Como usuario, quiero levantar el tablero y los seis agentes con un solo comando, y detenerlos con otro, para no abrir siete terminales.

- Un comando levanta el tablero y los seis agentes, espera a que todos respondan y muestra la URL de cada uno. Si alguno no arranca, lo dice y detiene los demás.
- Un comando (o Ctrl+C en el primero) detiene todo de forma ordenada.
- Se puede levantar un subconjunto de agentes (por ejemplo, solo `sm` y `po`).

## Historia 8 (P2): mandarle un mensaje a un agente desde la terminal
Como usuario, quiero un comando para mandarle un mensaje a un agente y ver su respuesta, para probar sin otra herramienta.

- El comando recibe el agente destino, el texto y opcionalmente la ceremonia. Muestra la respuesta del agente.
- Es el disparador que en la spec 003 se usará para iniciar una ceremonia ("arrancá la Refinement").

## Historia 9 (P1): ver qué hace cada agente
Como usuario, quiero ver en la terminal lo que cada agente recibe, dice y hace, para entender y depurar.

- Cada agente escribe en la terminal, con **un color por rol**: los mensajes que recibe, las herramientas que usa (con sus argumentos y si el tablero aceptó o rechazó), las consultas a otros agentes y su respuesta final.
- Cada agente deja además su propio log en un archivo, sin secretos.
- Todo en UTF-8 y en español.

## Fuera de alcance
- Ceremonias, agendas (`ceremonias/<ceremonia>.yaml`), timebox por turnos y actas: spec 003.
- Instrucciones completas de cada rol y conocimiento de proceso detallado: specs 003 y 004.
- Validación de los agentes con modelos reales: spec 005.
- Jira, AG-UI e interfaz gráfica.
- Memoria de conversación que sobreviva a un reinicio del agente.

## Preguntas abiertas
- Memoria entre mensajes: ¿el agente recuerda los mensajes anteriores de la misma conversación (mismo contexto A2A) mientras está levantado? Propuesta: sí, por contexto A2A y solo en memoria; se pierde al reiniciar.
- Profundidad máxima de consultas encadenadas por defecto. Propuesta: 2 (A consulta a B, B puede consultar a C, C ya no puede consultar).
