# Borrador de constitución · Scrum Agéntico

Borrador para `/speckit-constitution` (13/11/2026). Contexto completo en `docs/diseno.md`.

## Contexto

Scrum Agéntico es un **equipo Scrum de agentes de IA** que ejecuta ceremonias en automático, colaborando entre sí. Seis agentes independientes (Scrum Master, Product Owner, Tech Architect, Quality Engineer y dos Developers) se comunican por **A2A** y trabajan sobre un **tablero** expuesto como servidor **MCP**.

Hay que distinguir siempre dos mundos:
- **El sistema** (este repositorio): los agentes, el tablero, el lanzador. Lo rige esta constitución.
- **El producto que trabaja el equipo de agentes** (PsicoCMS): los agentes preparan su backlog; **nadie programa PsicoCMS en este repositorio**. Los requerimientos técnicos de PsicoCMS (Django, MySQL, etc.) son datos de entrada para los agentes, no restricciones de este sistema.

## Principios fundamentales

### I. Agentes independientes, protocolos estándar (NO NEGOCIABLE)

- Cada rol MUST ser un agente independiente: su propio proceso, su puerto, su Agent Card, sus instrucciones, su conocimiento y sus herramientas.
- Un agente MUST comunicarse con otro agente solo por **A2A**. Las llamadas a otros agentes se exponen al modelo como herramientas (p. ej. `consultar_po`) cuya descripción dice cuándo usarlas.
- Un agente MUST leer y modificar el tablero solo por **MCP**. Ningún agente accede directamente a la base del tablero ni a la memoria de otro agente.
- Un único programa genérico de agente sirve a todos los roles; cada rol es **configuración**, no código: `roles/<rol>/instrucciones.md`, `roles/<rol>/conocimiento/`, `roles/<rol>/agente.yaml`. Agregar un rol MUST NOT requerir programar.

**Razón**: el objetivo del proyecto es ver agentes que colaboran de verdad, con estándares interoperables, no un script que reparte turnos.

### II. Permisos por rol, impuestos por el sistema (NO NEGOCIABLE)

- Las reglas de estados de las user stories (quién puede mover qué estado y cuándo) están en `docs/user-stories-y-estados.md` y MUST hacerse cumplir en el servidor MCP del tablero, validando el rol que llama.
- Una transición no permitida MUST rechazarse con un error claro; el agente recibe el error y sigue.
- Cada agente MUST tener habilitadas solo las herramientas de su rol (declaradas en su `agente.yaml`). Las instrucciones del rol no otorgan permisos.

**Razón**: las reglas del proceso las garantiza el sistema, no la buena voluntad del modelo.

### III. Proceso fijo, decisiones libres

- La agenda de cada ceremonia (pasos, responsable de cada paso, criterios de entrada y salida, timebox) MUST ser un dato fijo en `ceremonias/<ceremonia>.yaml`, definido según el diseño del proceso (`docs/diseno.md`). El Scrum Master la sigue; no puede saltear pasos.
- Dentro de cada paso, cada agente decide qué decir: puede preguntar, objetar, estimar distinto o negarse.
- El timebox se expresa como cantidad máxima de turnos o mensajes por paso y por ceremonia; al alcanzarlo, el SM cierra el paso y registra lo pendiente.
- Las decisiones que cambian el tablero MUST salir del modelo como **salida estructurada** y validarse (esquema) antes de aplicarse.

**Razón**: un modelo probabilístico necesita un marco determinístico (el "harness") para que el proceso sea confiable y repetible.

### IV. Sala limpia (NO NEGOCIABLE)

- Los agentes MUST acceder solo a: la entrada del experimento (`experimento/`), los documentos de proceso que se les den como conocimiento, la configuración de su rol y el tablero.
- Las instrucciones y el conocimiento de cada rol MUST describir solo el rol y el proceso. MUST NOT incluir pistas sobre el dominio de la Feature (casos borde, reglas de negocio, decisiones esperadas).
- MUST NOT agregarse a este repositorio especificaciones, planes, código ni constituciones de PsicoCMS, ni el material de comparación del experimento.

**Razón**: el resultado del equipo de agentes se compara después con un camino hecho por humanos; cualquier pista lo invalida.

### V. Trazabilidad

- Cada ceremonia MUST dejar un **acta** en `actas/<AAAA-MM-DD_HH-MM-SS>_<ceremonia>/` con: la conversación completa (quién dijo qué), las decisiones, el resultado del DoR por story y los cambios hechos en el tablero.
- Cada agente MUST escribir en la terminal lo que dice y hace, con un color por rol, y dejar su propio log.
- Ningún log ni acta MUST contener secretos.

**Razón**: con varios procesos independientes, sin actas y logs no se puede entender ni depurar lo que pasó.

### VI. Dos niveles de prueba: el software y los agentes

**a) Tests del software (determinísticos).** Prueban la "plomería": el tablero, las reglas de estados y permisos, la comunicación A2A, la aplicación de decisiones al tablero, las actas.
- MUST usar un **LLM falso** con respuestas predefinidas: repetibles, rápidos y gratuitos. Tests con pytest, ejecutados con `uv run pytest`.
- Los casos de test MUST salir de los criterios de aceptación de la spec. Cada requisito funcional tiene al menos un test.
- Una tarea no está terminada si `uv run pytest` no está en verde.

**b) Validación de los agentes (probabilística).** Prueba el comportamiento: que cada agente cumpla su rol con calidad. Sigue el marco de Validate / Agent Quality Engineering: test cases con resultado esperado (ground truth), tipos de test (feature-based, faithfulness, role based, consistency con N corridas, dialog flow, routing de llamadas A2A/MCP, regresión contra una línea base) y loop de corrección.
- Cuando algo falla, se corrige la especificación del agente (`instrucciones.md`, `conocimiento/`, `agente.yaml`), no el código del sistema.
- Corre aparte, con una marca de pytest propia, y no por defecto (usa modelos reales y puede tener costo).
- La herramienta concreta se decide en la spec de validación.

**Proveedor de modelo configurable.** El mismo código de agente MUST poder usar tres proveedores, elegidos en `.env`: **falso** (tests del software), **Ollama** con un modelo local (ensayos de punta a punta sin costo; por defecto `qwen3:8b`, con modo de razonamiento y tamaño de contexto configurables) y **Claude** (validación de los agentes y el experimento). Los resultados del experimento MUST obtenerse con Claude.

**Razón**: lo determinístico se prueba como cualquier software; lo probabilístico se valida con criterios de calidad y corridas repetidas.

### VII. Simple y por etapas

- Se implementa solo lo que pide la spec actual; lo declarado fuera de alcance MUST NOT implementarse, ni "de paso".
- Preferir funciones y datos (YAML, Markdown) a jerarquías de clases; usar clases solo donde un SDK lo requiera.
- Código legible, comentarios mínimos, sin abstracciones que la spec no necesite.
- No romper lo anterior: las specs cerradas MUST mantener sus tests en verde.
- Ante una ambigüedad, consultar la spec y esta constitución; si sigue la duda, preguntar al usuario.

### VIII. Seguridad y costo

- Secretos (API key de Anthropic, credenciales de Jira) solo en `.env`, nunca en el código ni en git. `.env.example` lista las variables sin valores.
- MUST NOT usarse datos de clientes ni de empleadores. Los datos del experimento son los de PsicoCMS.
- Las llamadas al modelo MUST tener límites configurables (turnos por paso, tokens por respuesta) para acotar el costo y el tiempo de cada corrida. El proveedor y el modelo se configuran en `.env`, no en el código.

## Idioma y codificación

- Lo que dicen los agentes, actas, stories, criterios de aceptación, documentación y specs: **español**.
- Nombres de los estados de las stories: propios del sistema, en **inglés** (Draft, Prioritized, Refining, Ready, Committed…).
- Nombres en el código (módulos, funciones, variables, claves, tests): **español sin acentos ni ñ**.
- Nombres que impone un framework o SDK y términos técnicos sin traducción natural: inglés.
- Todo en **UTF-8** (archivos, logs, actas); Python configurado para UTF-8 en Windows.
- El agente de código se comunica con el usuario en español.

## Restricciones técnicas

- Python 3.13. Dependencias con uv (`pyproject.toml`, `uv.lock`); lint y formato con Ruff.
- A2A con el SDK oficial de Python (`a2a-sdk`, protocolo A2A 1.0). MCP con el SDK oficial de Python. Modelos: Claude vía el SDK de Anthropic; Ollama local (`qwen3:8b`); un LLM falso para tests.
- Tablero: primero un mock con SQLite (spec 001); después Jira.
- Todo corre en la PC del usuario (Windows, CMD, scripts de PowerShell). Los puertos de los agentes y del tablero se configuran en un único archivo.
- Un lanzador levanta el tablero y los seis agentes; un cliente A2A de línea de comandos permite hablarle al SM.

## Flujo de trabajo

- Cada funcionalidad sigue el ciclo de Spec Kit (specify → clarify → plan → tasks → analyze → implement), en su propia rama de git.
- El plan MUST incluir una verificación explícita contra esta constitución.
- Las dependencias nuevas se agregan con `uv add` y MUST justificarse en el plan. El agente de código no instala software del sistema.
- Al terminar una spec: `uv run pytest` en verde, prueba manual del usuario según los criterios de aceptación, y commit. El agente se detiene para que el usuario pruebe antes de pasar a la siguiente spec.

## Gobernanza

- Esta constitución prevalece sobre cualquier otra práctica. Si una spec o un plan la contradicen, se corrige el documento o se enmienda la constitución, nunca se ignora.
- Las enmiendas las decide el usuario y se hacen con `/speckit-constitution`, con versionado semántico: MAJOR cuando se quita o redefine un principio; MINOR cuando se agrega un principio o sección; PATCH para aclaraciones.
- Cumplimiento: cada plan verifica la constitución y cada `/speckit-analyze` señala como críticas las violaciones de principios NO NEGOCIABLES.
