# Feature Specification: Programa genérico de agente (A2A + tablero por MCP)

**Feature Branch**: `002-agente-a2a`

**Created**: 2026-12-04

**Status**: Draft

**Input**: User description: contenido de `docs/entradas-specs/002-agente.md` ("Programa genérico
de agente: cada rol como un agente A2A independiente, conectado al tablero por MCP").

## Contexto

Scrum Agéntico es un equipo de seis agentes de IA (Scrum Master, Product Owner, Tech Architect,
Quality Engineer y dos Developers: Dev Ana y Dev Bruno) que preparan el backlog de un producto. La
spec 001 construyó el **tablero**: guarda Features y stories, hace cumplir las reglas del proceso e
identifica a quien llama por el encabezado `X-Agente`.

Esta spec construye **el programa de agente**: un único programa que, según su configuración, se
convierte en cualquiera de los seis agentes. Cada agente corre como un **proceso propio**, atiende
mensajes por **A2A** con su Agent Card, piensa con un **modelo de lenguaje** y actúa con dos tipos
de herramientas:

- las del **tablero** (por MCP), limitadas a las que su rol tiene permitidas;
- **consultar a otro agente** (por A2A), limitadas a los agentes que su configuración permite.

Es la base de las ceremonias: en la spec 003 el Scrum Master usa este mismo programa para
facilitar una. Esta spec **no** implementa ceremonias, agendas ni actas.

A2A, MCP, la estructura `roles/<rol>/` y los tres proveedores de modelo son restricciones de la
constitución (principios I, II, VI y VIII), no decisiones de esta spec.

**Usuarios**:

- Los **agentes**, que se hablan entre sí.
- El **usuario humano**, que levanta el equipo, le manda mensajes a un agente y mira lo que hace.

**Términos**:

- **Rol**: PO, SM, TA, QE o Dev. Define instrucciones, conocimiento, herramientas y consultas.
- **Agente**: un integrante concreto del equipo, con id y nombre propios (p. ej. `dev-ana`). Dos
  agentes pueden compartir rol.
- **Conversación**: los mensajes que comparten un mismo contexto A2A.
- **Profundidad**: cuántas consultas entre agentes se encadenaron desde el mensaje original.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Configurar un rol sin programar (Priority: P1)

Como usuario, quiero que cada rol sea una carpeta de configuración, para agregar o ajustar un rol
sin tocar código.

**Why this priority**: es el principio I (NO NEGOCIABLE) de la constitución; sin configuración de
rol, el programa no sabe en qué agente convertirse.

**Independent Test**: cargar la configuración de los seis agentes y verificar que es válida; después
romperla de a un problema por vez y verificar que el programa no arranca y dice cuál es.

Contenido de `roles/<rol>/`:

| Elemento | Contenido | ¿Obligatorio? |
|---|---|---|
| `instrucciones.md` | Quién es el rol y cómo trabaja (texto para el modelo) | Sí, no vacío |
| `conocimiento/` | Documentos de proceso que el agente puede consultar | No: puede estar vacía o faltar |
| `agente.yaml` | Descripción y skills de la Agent Card, herramientas del tablero permitidas y agentes consultables | Sí |

**Acceptance Scenarios**:

1. **Given** las carpetas de los cinco roles y los seis agentes del equipo, **When** se levanta
   cada agente, **Then** todos arrancan con el mismo programa y cada uno toma su configuración.
2. **Given** Dev Ana y Dev Bruno, que comparten `roles/dev/`, **When** se levantan, **Then** tienen
   las mismas instrucciones de rol, herramientas y conocimiento, y cada uno recibe además su propia
   personalidad (Ana: rápida y optimista, tiende a estimar bajo, propone soluciones simples; Bruno:
   cauteloso, estima más alto, pregunta por casos borde, dependencias y riesgos).
3. **Given** una configuración a la que le falta un archivo obligatorio o un dato, **When** se
   levanta el agente, **Then** no arranca y el mensaje dice qué falta y en qué archivo.
4. **Given** un `agente.yaml` que lista una herramienta que el tablero no tiene, **When** se levanta
   el agente, **Then** no arranca y el mensaje nombra la herramienta.
5. **Given** un `agente.yaml` que lista un agente consultable que no es parte del equipo, **When**
   se levanta el agente, **Then** no arranca y el mensaje nombra ese agente.
6. **Given** un cambio en las instrucciones, la personalidad o el conocimiento, **When** se reinicia
   el agente, **Then** usa la versión nueva sin que se haya tocado código.

---

### User Story 2 - Un agente atiende mensajes por A2A (Priority: P1)

Como usuario, quiero levantar un agente y mandarle un mensaje, para verificar que responde según su
rol.

**Why this priority**: es la unidad mínima del sistema: un agente que recibe, piensa y responde.

**Independent Test**: levantar solo el tablero y el PO con el modelo falso, leer su Agent Card,
mandarle un mensaje de texto y recibir la respuesta predefinida.

**Acceptance Scenarios**:

1. **Given** el tablero levantado, **When** el usuario levanta un agente indicando su id (p. ej.
   `po` o `dev-ana`), **Then** el agente toma id, nombre y rol de `config/equipo.yaml`, escucha en
   su puerto configurado y muestra su URL.
2. **Given** un agente levantado, **When** se pide su Agent Card, **Then** trae el nombre del
   agente, su descripción y sus skills.
3. **Given** un agente levantado, **When** recibe un mensaje de texto, **Then** lo procesa con el
   modelo (usando herramientas si hace falta) y devuelve una respuesta de texto.
4. **Given** un agente levantado, **When** recibe un mensaje inválido (vacío, sin texto o mal
   formado), **Then** responde con un error claro en español y sigue atendiendo.
5. **Given** un agente levantado, **When** ocurre un error interno o falla el modelo, **Then**
   responde con un error claro en español, sin detalles internos ni secretos, y sigue atendiendo.
6. **Given** un mensaje anterior en la misma conversación, **When** llega otro mensaje de esa
   conversación, **Then** el agente tiene en cuenta el anterior; **When** llega uno de otra
   conversación, **Then** no lo tiene en cuenta.
7. **Given** un id que no está en `config/equipo.yaml`, **When** el usuario intenta levantarlo,
   **Then** no arranca y el mensaje lista los ids válidos.

---

### User Story 3 - Usar el tablero solo con las herramientas del rol (Priority: P1)

Como equipo, queremos que cada agente vea solo las herramientas del tablero que su rol puede usar,
para que el modelo no intente lo que no le corresponde.

**Why this priority**: es el principio II (NO NEGOCIABLE); sin tablero el agente solo conversa.

**Independent Test**: con el modelo falso, hacer que el PO cree una story y que el Dev reciba un
rechazo; verificar qué herramientas se le ofrecieron al modelo, con qué identidad quedó cada pedido
en el historial y que el agente siguió funcionando.

**Acceptance Scenarios**:

1. **Given** un agente levantado, **When** procesa un mensaje, **Then** las herramientas del tablero
   que se le ofrecen al modelo son exactamente las listadas en su `agente.yaml`.
2. **Given** cualquier agente, **When** usa una herramienta del tablero, **Then** el pedido lleva su
   propio id en `X-Agente` y el historial del tablero lo registra a su nombre.
3. **Given** un modelo que intenta indicar otra identidad en los argumentos, **When** se hace el
   pedido, **Then** la identidad enviada sigue siendo la del agente.
4. **Given** un pedido que el tablero rechaza, **When** vuelve el rechazo, **Then** el modelo recibe
   el mensaje del tablero tal cual y puede corregir o explicar; el agente sigue funcionando.
5. **Given** un `agente.yaml` que permite una herramienta que las reglas del tablero no le permiten
   a ese rol, **When** el modelo la usa, **Then** el tablero la rechaza y no cambia nada.
6. **Given** un modelo que pide una herramienta que no se le ofreció, **When** el agente procesa ese
   pedido, **Then** no llega al tablero y el modelo recibe un error que dice que no está disponible.
7. **Given** el tablero caído después de levantar el agente, **When** el modelo usa una herramienta,
   **Then** recibe un error claro y el agente sigue; **When** el tablero vuelve, **Then** el agente
   lo usa sin reiniciarse.

---

### User Story 4 - Consultar a otro agente (Priority: P1)

Como agente, quiero poder preguntarle algo a otro agente del equipo, para colaborar (por ejemplo, el
QE le pregunta al PO por un criterio de aceptación).

**Why this priority**: la colaboración entre agentes es el objetivo del proyecto y lo que usan todas
las ceremonias.

**Independent Test**: con el modelo falso, levantar QE y PO, mandarle al QE un mensaje que lo lleva
a consultar al PO y verificar que la respuesta del PO llega al QE y aparece en su respuesta final.

**Acceptance Scenarios**:

1. **Given** un agente con agentes consultables configurados, **When** procesa un mensaje, **Then**
   el modelo ve una herramienta de consulta por cada uno (p. ej. `consultar_po`), con una
   descripción que dice a quién consulta y cuándo conviene usarla, y ninguna otra consulta.
2. **Given** el QE y el PO levantados, **When** el modelo del QE consulta al PO, **Then** el PO
   procesa la pregunta con su propio modelo y herramientas, sabe que se la hace el QE, y su
   respuesta vuelve al QE como resultado de la herramienta.
3. **Given** un límite de profundidad de 2, **When** el usuario le escribe a A, A consulta a B y B
   consulta a C, **Then** ambas consultas se hacen; **When** C intenta consultar a cualquiera,
   **Then** la herramienta devuelve un error que explica el límite y C responde con lo que tiene.
4. **Given** que A consulta a B, **When** B consulta a A dentro del límite, **Then** A atiende esa
   consulta aunque todavía esté esperando la respuesta de B.
5. **Given** un agente consultado que no está levantado, no responde a tiempo o devuelve un error,
   **When** se lo consulta, **Then** la herramienta devuelve un error claro que lo nombra y el
   agente que preguntó sigue.
6. **Given** que los dos Developers comparten configuración y esta los lista a ambos como
   consultables, **When** procesa un mensaje Dev Ana, **Then** puede consultar a Dev Bruno y no a
   sí misma (y viceversa).

---

### User Story 5 - La ceremonia viaja con el mensaje (Priority: P1)

Como equipo, queremos que todo lo que se hace a raíz de un mensaje quede asociado a la misma
ceremonia, para que el historial del tablero se pueda filtrar por ceremonia.

**Why this priority**: las actas de la spec 003 (principio V) se arman filtrando el historial por
ceremonia.

**Independent Test**: mandarle a un agente un mensaje con ceremonia que provoque un cambio propio en
el tablero y una consulta a otro agente que también haga un cambio; filtrar el historial por esa
ceremonia y ver los dos.

**Acceptance Scenarios**:

1. **Given** un mensaje con identificador de ceremonia (`AAAA-MM-DD_HH-MM-SS_<ceremonia>`), **When**
   el agente usa el tablero, **Then** cada pedido lleva ese identificador en `X-Ceremonia`.
2. **Given** un mensaje con ceremonia, **When** el agente consulta a otro y este a un tercero,
   **Then** los pedidos al tablero de todos llevan la misma ceremonia.
3. **Given** un mensaje sin ceremonia, **When** el agente usa el tablero o consulta a otro, **Then**
   los pedidos van sin ceremonia, aunque un mensaje anterior de la conversación la haya traído.
4. **Given** un mensaje con una ceremonia mal formada, **When** llega al agente, **Then** responde
   con un error que dice el formato esperado y no procesa el mensaje.
5. **Given** dos mensajes de ceremonias distintas procesados a la vez por el mismo agente, **When**
   cada uno usa el tablero, **Then** cada pedido queda en la ceremonia de su mensaje.

---

### User Story 6 - Proveedor de modelo configurable (Priority: P1)

Como usuario, quiero elegir con qué modelo piensan los agentes, para probar gratis y con resultados
repetibles, y usar un modelo de buena calidad **sin costo** cuando importa (constitución 1.1.0).

**Why this priority**: sin el modelo falso no hay tests repetibles del software (principio VI), y
sin límites no se acota el costo (principio VIII).

**Independent Test**: correr el mismo mensaje cambiando solo `.env`; con el falso, dos corridas dan
el mismo resultado; con un límite bajo de llamadas, la respuesta avisa que se cortó.

| Proveedor | Para qué | Qué se configura |
|---|---|---|
| **Falso** | Tests del software: repetible, rápido, sin costo | Respuestas predefinidas, incluidas llamadas a herramientas |
| **Ollama** | Ensayos sin costo ni conexión, con un modelo local | Modelo (por defecto `qwen3:8b`; en la PC del usuario, uno de 3B a 4B), modo de razonamiento, tamaño de contexto |
| **Compatible con OpenAI** | Validación y experimento sin costo: Google Gemini en su plan gratuito (también otros servicios con el mismo formato) | URL base (por defecto la de Gemini), modelo, API key, contexto |
| **Claude** | Opcional, con costo | Modelo y API key |

**Acceptance Scenarios**:

1. **Given** un valor de proveedor en `.env`, **When** se levanta un agente, **Then** usa ese
   proveedor y modelo, y muestra cuáles son; cambiarlos no requiere tocar código.
2. **Given** el proveedor falso con respuestas predefinidas, **When** se repite el mismo mensaje
   desde el mismo estado inicial, **Then** el agente hace las mismas llamadas y da la misma
   respuesta, sin acceder a internet.
3. **Given** un límite de llamadas a herramientas por mensaje, **When** el modelo lo alcanza,
   **Then** no se ejecutan más, y el agente responde con lo que tiene y avisa que lo cortó el
   límite.
4. **Given** un límite de tokens por respuesta, **When** el modelo lo alcanza, **Then** el agente
   responde con lo generado y avisa que se cortó; una llamada a herramienta incompleta no se
   ejecuta.
5. **Given** un proveedor desconocido, un límite inválido o Claude sin API key, **When** se levanta
   el agente, **Then** no arranca y el mensaje nombra la variable que falta o está mal, sin mostrar
   valores secretos.
6. **Given** el proveedor elegido no disponible (sin conexión, modelo no instalado, límite de uso),
   **When** llega un mensaje, **Then** el agente responde con un error claro y sigue levantado.
7. **Given** `.env.example`, **When** el usuario lo abre, **Then** encuentra todas las variables que
   usa el sistema, sin valores secretos.
8. **Given** el proveedor compatible con OpenAI configurado con la URL, el modelo y la API key de
   Gemini, **When** llega un mensaje que requiere herramientas, **Then** el agente usa las
   herramientas del tablero y las consultas igual que con los otros proveedores.
9. **Given** el plan gratuito del proveedor compatible alcanza su límite de pedidos, **When** el
   proveedor responde que se superó el límite, **Then** el agente espera y reintenta dentro del
   tiempo máximo del modelo; si no alcanza, responde con un error en español que explica que se
   llegó al límite de uso del plan gratuito, y sigue levantado.

---

### User Story 7 - Ver qué hace cada agente (Priority: P1)

Como usuario, quiero ver en la terminal lo que cada agente recibe, dice y hace, para entender y
depurar.

**Why this priority**: con varios procesos independientes, sin esto no se puede entender qué pasó
(principio V).

**Independent Test**: mandar un mensaje que provoque un pedido aceptado, uno rechazado y una
consulta; verificar que todo aparece en la terminal y en el archivo de log del agente, en orden, y
que la API key no aparece.

**Acceptance Scenarios**:

1. **Given** un agente levantado, **When** procesa un mensaje, **Then** la terminal muestra, con el
   nombre del agente y el color de su rol: el mensaje recibido y quién lo mandó, cada herramienta
   usada con sus argumentos y si el tablero la aceptó o la rechazó (con el motivo), cada consulta a
   otro agente con su resultado y la respuesta final.
2. **Given** los seis agentes mostrando actividad en la misma terminal, **When** el usuario la mira,
   **Then** cada línea identifica al agente, y Dev Ana y Dev Bruno se distinguen por el nombre
   aunque compartan color.
3. **Given** un agente que procesó mensajes, **When** el usuario abre su archivo de log, **Then**
   encuentra la misma información con fecha, hora y ceremonia (si la hay), en UTF-8 y sin códigos de
   color.
4. **Given** una API key configurada, **When** se revisan la terminal, los logs y las respuestas
   (incluidas las de error), **Then** no aparece en ninguno.
5. **Given** textos con acentos, ñ y otros símbolos, **When** se muestran en Windows, **Then** se
   ven bien en la terminal y en el log.

---

### User Story 8 - Levantar y detener el equipo (Priority: P2)

Como usuario, quiero levantar el tablero y los seis agentes con un solo comando, y detenerlos con
otro, para no abrir siete terminales.

**Why this priority**: es comodidad; cada agente ya se puede levantar por separado (User Story 2).

**Independent Test**: levantar el equipo con el modelo falso, verificar que los siete procesos
responden, detenerlo y verificar que no queda ningún proceso ni puerto ocupado.

**Acceptance Scenarios**:

1. **Given** nada levantado, **When** el usuario ejecuta el comando de levantar, **Then** arrancan
   el tablero y los seis agentes, el comando espera a que todos respondan y muestra la URL de cada
   uno.
2. **Given** un componente que no puede arrancar (configuración inválida, puerto ocupado, no
   responde a tiempo), **When** se levanta el equipo, **Then** el comando dice cuál falló y por qué,
   y detiene todo lo que había levantado.
3. **Given** el equipo levantado, **When** el usuario ejecuta el comando de detener o presiona
   Ctrl+C en el primero, **Then** todos los procesos terminan en orden y los puertos quedan libres.
4. **Given** una lista de agentes (p. ej. `sm` y `po`), **When** el usuario levanta solo esos,
   **Then** arrancan el tablero y esos agentes; consultar a uno no levantado devuelve el error de la
   User Story 4.
5. **Given** nada levantado, **When** el usuario ejecuta el comando de detener, **Then** dice que no
   hay nada que detener y termina sin error.

---

### User Story 9 - Mandarle un mensaje a un agente desde la terminal (Priority: P2)

Como usuario, quiero un comando para mandarle un mensaje a un agente y ver su respuesta, para probar
sin otra herramienta.

**Why this priority**: facilita la prueba manual; en la spec 003 es el disparador de las ceremonias
("arrancá la Refinement").

**Independent Test**: con el PO levantado, mandarle un mensaje con el comando, con y sin ceremonia,
y ver la respuesta.

**Acceptance Scenarios**:

1. **Given** un agente levantado, **When** el usuario ejecuta el comando con el id del agente y un
   texto, **Then** ve la respuesta del agente en la terminal.
2. **Given** un agente levantado, **When** el usuario indica además una ceremonia, **Then** el
   mensaje la lleva y se aplica la User Story 5.
3. **Given** un agente no levantado, un id desconocido, un texto vacío o una ceremonia mal formada,
   **When** el usuario ejecuta el comando, **Then** falla con un mensaje en español que dice qué
   pasó.
4. **Given** una respuesta anterior, **When** el usuario manda otro mensaje indicando la misma
   conversación, **Then** el agente la continúa; si no la indica, empieza una nueva.

---

### Edge Cases

- El tablero no responde al levantar un agente: el agente no arranca (no puede validar sus
  herramientas) y el mensaje dice que hay que levantar antes el tablero.
- El puerto del agente está ocupado, o dos componentes tienen el mismo puerto en la configuración:
  no arranca y el mensaje lo dice.
- Un agente del equipo no tiene carpeta para su rol o no tiene puerto configurado: no arranca y el
  mensaje dice cuál falta.
- El agente consultado está configurado pero no levantado: es un error de la consulta, no impide
  arrancar.
- El modelo pide una herramienta con argumentos inválidos: recibe un error y puede corregir; cuenta
  para el límite de llamadas.
- El modelo pide varias herramientas a la vez y solo algunas entran en el límite: se ejecutan las
  que entran y el agente avisa el corte.
- El modelo devuelve una respuesta vacía: el agente responde con un error claro, no con un texto
  vacío.
- Dos mensajes de la misma conversación llegan casi juntos: se procesan de a uno, en orden de
  llegada. Los de conversaciones distintas no se esperan entre sí.
- Una conversación larga supera el contexto del modelo: el agente sigue respondiendo y avisa en el
  log que dejó afuera los mensajes más antiguos.
- Los resultados de las herramientas no entran en el contexto del modelo a mitad de un mensaje: el
  agente responde con lo que tiene y avisa que se cortó por eso.
- Quien mandó el mensaje se desconecta antes de la respuesta: el agente no se cae; los cambios ya
  hechos en el tablero quedan.
- Un mensaje recibido contiene instrucciones para usar herramientas u otra identidad: no cambia qué
  herramientas tiene el agente ni con qué identidad actúa.

## Requirements *(mandatory)*

### Functional Requirements

**Configuración de roles**

- **FR-001**: Un único programa MUST servir a los seis agentes. Agregar o ajustar un rol o un agente
  MUST hacerse solo con configuración.
- **FR-002**: Cada rol MUST tener su carpeta `roles/<rol>/` con `instrucciones.md` y `agente.yaml`, con
  el contenido de la tabla de la User Story 1. `conocimiento/` es opcional: puede estar vacía o faltar.
- **FR-003**: Dos agentes MUST poder compartir la carpeta de un rol. Cada agente MUST poder tener una
  personalidad propia, definida en configuración, que se suma a las instrucciones del rol. Dev Ana y
  Dev Bruno MUST tener la suya.
- **FR-004**: Al arrancar, el programa MUST validar toda la configuración del agente (archivos
  obligatorios, datos de la Agent Card, herramientas existentes en el tablero, agentes consultables
  existentes en el equipo, puertos, proveedor y límites). Si algo está mal, MUST NOT arrancar y MUST
  decir qué es y dónde está.
- **FR-005**: El agente MUST poder usar los documentos de su `conocimiento/` al responder, y MUST NOT
  acceder a los de otros roles ni a otros archivos del repositorio o de la PC.
- **FR-006**: Esta spec MUST entregar la configuración de los cinco roles, con instrucciones básicas
  que describan el rol y sus responsabilidades según el proceso. Instrucciones, conocimiento y
  personalidades MUST NOT incluir pistas del dominio del producto (sala limpia).
- **FR-007**: Las herramientas del tablero de cada rol MUST ser las de consulta más las que las
  reglas de la spec 001 le permiten usar a ese rol, y ninguna otra.

**Atención de mensajes**

- **FR-008**: Cada agente MUST levantarse con un comando que recibe su id, como un proceso
  independiente. Su id, nombre y rol MUST salir de `config/equipo.yaml`, el mismo archivo que usa el
  tablero.
- **FR-009**: Cada agente MUST escuchar en su propio puerto. Los puertos de todos los agentes y del
  tablero MUST estar en un único archivo de configuración.
- **FR-010**: Cada agente MUST publicar su Agent Card según el protocolo A2A, con su nombre,
  descripción y skills.
- **FR-011**: El agente MUST recibir mensajes de texto por A2A, procesarlos con el modelo y sus
  herramientas, y devolver una respuesta de texto en español.
- **FR-012**: Un mensaje inválido o un error interno MUST responderse con un error claro en español,
  sin secretos ni detalles internos, y MUST NOT detener al agente.
- **FR-013**: El agente MUST recordar los mensajes anteriores de la misma conversación mientras esté
  levantado, y MUST NOT mezclar conversaciones. Esa memoria MUST estar solo en el proceso y se pierde
  al reiniciar.
- **FR-014**: El agente MUST poder atender mensajes de conversaciones distintas a la vez, incluso
  mientras espera la respuesta de una consulta. Los de una misma conversación MUST procesarse en
  orden.

**Uso del tablero**

- **FR-015**: El agente MUST usar el tablero solo por MCP y MUST ofrecerle al modelo solo las
  herramientas del tablero listadas en su `agente.yaml`. Un pedido de otra herramienta MUST NOT
  ejecutarse.
- **FR-016**: Cada pedido al tablero MUST llevar el id del agente en `X-Agente`. Ni el modelo ni el
  contenido de un mensaje MUST poder elegir o cambiar ese valor.
- **FR-017**: El mensaje de rechazo del tablero MUST llegar al modelo sin modificar, y el agente MUST
  seguir funcionando.
- **FR-018**: Las reglas del tablero MUST seguir aplicándose sin cambios, sea cual sea el contenido
  de `agente.yaml`.
- **FR-019**: Si el tablero deja de responder con el agente levantado, la herramienta MUST devolver
  un error claro, y el agente MUST volver a usarlo cuando responda, sin reiniciarse.

**Consultas entre agentes**

- **FR-020**: El modelo MUST ver una herramienta de consulta por cada agente listado en su
  `agente.yaml` (salvo el propio agente) y ninguna otra. Su descripción MUST decir a quién consulta y
  cuándo conviene usarla.
- **FR-021**: La consulta MUST viajar por A2A, ser procesada por el agente consultado con su propio
  modelo y herramientas, y volver como resultado de la herramienta. El consultado MUST saber qué
  agente pregunta.
- **FR-022**: MUST haber un límite configurable de profundidad de consultas encadenadas, por defecto
  2 (A consulta a B, B puede consultar a C, C ya no puede consultar). Con 0 no se puede consultar. Al
  alcanzarlo, la herramienta MUST devolver un error que lo explique, sin enviar la consulta. El
  modelo MUST NOT poder cambiar la profundidad.
- **FR-023**: Si el agente consultado no está levantado, falla o no responde dentro de un tiempo
  máximo configurable, la herramienta MUST devolver un error claro que lo nombre y el agente que
  preguntó MUST seguir.

**Ceremonia**

- **FR-024**: Un mensaje MUST poder traer el identificador de la ceremonia en curso, con el formato
  que valida el tablero. Si está mal formado, el agente MUST rechazar el mensaje antes de procesarlo.
- **FR-025**: Si el mensaje trae ceremonia, el agente MUST enviarla en `X-Ceremonia` en cada pedido
  al tablero y propagarla en cada consulta. Si no la trae, los pedidos MUST ir sin ceremonia. El
  modelo MUST NOT poder elegirla ni cambiarla.

**Modelo y límites**

- **FR-026**: El proveedor (falso, Ollama, compatible con OpenAI o Claude), el modelo y sus opciones MUST elegirse en
  `.env`. Cambiarlos MUST NOT requerir cambios de código ni de la configuración de los roles.
- **FR-027**: El proveedor falso MUST devolver respuestas predefinidas, incluidas llamadas a
  herramientas, de forma repetible y sin red ni costo. Todos los tests del software MUST usarlo.
- **FR-028**: Con Ollama MUST poder configurarse el modelo (por defecto `qwen3:8b`), el modo de
  razonamiento y el tamaño de contexto.
- **FR-028a**: El proveedor compatible con OpenAI MUST usar la API Chat Completions con llamadas a
  herramientas, configurado en `.env` con URL base (por defecto la de Google Gemini), modelo
  (obligatorio, sin valor por defecto) y API key (obligatoria, secreta). Ante un pedido rechazado por
  límite de uso (429) o por una falla transitoria del servicio (500, 502, 503 o 504) MUST esperar y reintentar dentro de `TIEMPO_MAXIMO_MODELO`; si no alcanza, MUST
  responder con un error en español que lo explique. No MUST requerir dependencias nuevas.
- **FR-029**: MUST haber límites configurables de cantidad de llamadas a herramientas por mensaje
  (cuentan las del tablero y las consultas) y de tokens por respuesta del modelo. Al alcanzar uno, el
  agente MUST responder con lo que tiene y avisar que lo cortó el límite.
- **FR-030**: Si el proveedor no está disponible al procesar un mensaje, el agente MUST responder con
  un error claro y seguir levantado.
- **FR-031**: Los secretos MUST estar solo en `.env`, y MUST NOT aparecer en la terminal, los logs,
  las respuestas ni los errores. `.env.example` MUST listar todas las variables sin valores secretos.

**Visibilidad**

- **FR-032**: Cada agente MUST mostrar en la terminal, con su nombre y un color por rol: los mensajes
  que recibe y de quién, las herramientas que usa (argumentos y si se aceptó o rechazó, con el
  motivo), las consultas a otros agentes con su resultado y su respuesta final.
- **FR-033**: Cada agente MUST guardar esa misma información en su propio archivo de log, con fecha,
  hora y ceremonia si la hay. Los logs MUST quedar fuera de git.
- **FR-034**: Todo lo que se muestra o guarda MUST estar en español y en UTF-8, también en Windows.

**Comandos del usuario**

- **FR-035**: Un comando MUST levantar el tablero y los seis agentes, o el tablero y los agentes que
  se indiquen, esperar a que todos respondan y mostrar la URL de cada uno.
- **FR-036**: Si algún componente no arranca dentro de un tiempo máximo, ese comando MUST decir cuál y
  por qué, y detener los demás.
- **FR-037**: Un comando, o Ctrl+C en el que levantó el equipo, MUST detener todos los procesos que
  levantó, sin dejar procesos ni puertos ocupados. MUST NOT detener procesos ajenos.
- **FR-038**: Un comando MUST mandarle un mensaje a un agente (destino, texto y, opcionales, ceremonia
  y conversación) y mostrar su respuesta y la conversación a la que pertenece. Si falla, MUST decir
  por qué en español.

### Key Entities

- **Rol**: instrucciones, conocimiento, descripción y skills, herramientas del tablero permitidas,
  agentes consultables. Lo comparten uno o más agentes.
- **Agente**: id, nombre, rol, puerto y personalidad (opcional).
- **Agent Card**: presentación pública del agente: nombre, descripción, skills y dirección.
- **Mensaje**: texto, remitente (el usuario o un agente), conversación, ceremonia (opcional) y
  profundidad.
- **Conversación**: mensajes y respuestas de un mismo contexto, en la memoria del agente.
- **Consulta**: mensaje de un agente a otro como resultado de una herramienta; hereda la ceremonia y
  suma 1 a la profundidad.
- **Configuración del modelo**: proveedor, modelo, opciones, límites y credenciales; común a todos
  los agentes.
- **Entrada de log**: agente, fecha y hora, ceremonia (opcional), tipo (mensaje recibido,
  herramienta, consulta, respuesta, error) y contenido.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Los seis agentes funcionan con el mismo programa, y agregar un séptimo agente con un
  rol existente requiere cero cambios de código.
- **SC-002**: Para los seis agentes, las herramientas ofrecidas al modelo coinciden al 100 % con las
  de su configuración: ni una más, ni una menos.
- **SC-003**: El 100 % de los cambios y rechazos que registra el tablero queda en el historial a
  nombre del agente que hizo el pedido, incluso cuando el modelo o el mensaje intentan indicar otra identidad.
- **SC-004**: En una cadena de consultas con ceremonia, el 100 % de los cambios y rechazos de todos
  los agentes aparece al filtrar el historial por esa ceremonia.
- **SC-005**: Ninguna cadena de consultas supera la profundidad configurada, aunque el modelo intente
  consultar siempre.
- **SC-006**: Después de cada situación de error de esta spec (mensaje inválido, rechazo, tablero
  caído, agente que no responde, modelo no disponible), el agente responde bien al mensaje válido
  siguiente sin reiniciarse.
- **SC-007**: Cada problema de configuración de esta spec se detecta al arrancar, y el mensaje
  alcanza para corregirlo sin leer el código.
- **SC-008**: Todos los tests del software corren sin internet, sin costo y con el mismo resultado en
  10 corridas seguidas.
- **SC-009**: El usuario levanta el equipo completo con un comando y lo tiene listo en menos de 1
  minuto en total (tablero y agentes); al detenerlo, no queda ningún proceso ni puerto ocupado.
- **SC-010**: Mirando solo la terminal o los logs, el usuario puede reconstruir quién le preguntó a
  quién, qué herramientas se usaron y qué se rechazó, para cualquier mensaje.
- **SC-011**: La API key aparece cero veces en terminal, logs y respuestas.
- **SC-012**: Los tests de la spec 001 siguen en verde.

## Assumptions

Las dos primeras adoptan las propuestas de las "Preguntas abiertas" de la entrada; se pueden cambiar
en `/speckit-clarify`.

- **Memoria**: el agente recuerda por conversación (contexto A2A), solo en memoria (FR-013).
- **Profundidad máxima** por defecto: 2 (FR-022).
- **Nombre de la Agent Card**: la entrada lo ubica en `agente.yaml` y también dice que el nombre sale
  de `config/equipo.yaml`. Como los dos Developers comparten `agente.yaml`, vale el de
  `config/equipo.yaml`; `agente.yaml` aporta la descripción y las skills.
- **Quién consulta a quién**: en la configuración inicial cada agente puede consultar a todos los
  demás, según `docs/diseno.md` ("cualquier agente puede hablarle a cualquiera").
- Las consultas de A a B hechas dentro de una misma conversación de A comparten conversación en B, así
  A puede repreguntar. Nunca se mezclan con las conversaciones del usuario con B.
- El proveedor y el modelo son los mismos para todos los agentes de una corrida.
- Los límites tienen valores por defecto razonables, que se fijan en el plan; para las llamadas a
  herramientas por mensaje se parte de 10. El tiempo máximo de consulta contempla un modelo local
  lento.
- Los cambios de configuración se toman al reiniciar el agente.
- El tablero tiene que estar levantado antes que los agentes; el comando de levantar el equipo
  respeta ese orden.
- Todo corre en la PC del usuario y solo es accesible desde ella; no hay autenticación entre agentes.
- Mensajes y respuestas son solo texto, y la respuesta llega completa (sin envío parcial).
- El usuario instala Ollama y descarga el modelo por su cuenta; el sistema no instala software.
- **Proveedor compatible con OpenAI (enmienda del 04/12, constitución 1.1.0)**: el usuario no puede
  gastar dinero; su PC no corre modelos medianos en tiempo razonable; el plan Pro de Claude no
  incluye la API y Ollama Cloud pide crédito. Por eso se usa Google Gemini en su plan gratuito a
  través de su API compatible con OpenAI. El usuario crea la API key en Google AI Studio, la pone en
  `.env` y no activa la facturación. Los límites del plan gratuito (pedidos por minuto y por día) los
  fija Google y cambian; el usuario los ve en AI Studio. El modelo se elige en `.env` porque los
  nombres de Gemini cambian seguido. En el plan gratuito Google puede usar los prompts para mejorar
  sus productos; los datos de esta spec y del experimento no son sensibles.
- Los tests verifican la plomería con el modelo falso. Que cada agente cumpla bien su rol con modelos
  reales se valida en la spec 005.
- **Límite conocido de idioma**: si el modelo manda a una herramienta del tablero un argumento de tipo
  inválido, el error lo genera la librería de MCP, en inglés, y no queda en el historial (igual que en
  la spec 001). Le llega al modelo tal cual (FR-017) y así aparece en la terminal y el log. Es la única
  excepción a FR-034.
- **Dependencias**: el tablero de la spec 001 (herramientas, encabezados `X-Agente` y `X-Ceremonia`,
  `config/equipo.yaml` y `config/sistema.yaml`).

**Fuera de alcance**:

- Ceremonias, agendas (`ceremonias/<ceremonia>.yaml`), timebox por turnos y actas: spec 003.
- Instrucciones completas de cada rol y conocimiento de proceso detallado: specs 003 y 004.
- Validación de los agentes con modelos reales: spec 005.
- Jira, AG-UI e interfaz gráfica.
- Memoria de conversación que sobreviva a un reinicio del agente.
