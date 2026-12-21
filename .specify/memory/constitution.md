<!--
Sync Impact Report (enmienda 1.2.1, 2026-12-08)
- Cambio de versión: 1.2.0 → 1.2.1 (PATCH: redacción y nombres, sin cambio de reglas)
- Idioma y codificación: los nombres de los estados de las stories se describen como propios del
  sistema, en inglés, y se actualizan los ejemplos a los nombres vigentes.
- Principio III: la agenda de cada ceremonia se define según `docs/diseno.md`.
- Mismos estados, transiciones y permisos. Ningún principio cambia.
- Plantillas dependientes: sin cambios (leen la constitución en tiempo de ejecución).
- Enmienda redactada por Claude a pedido del usuario, fuera de /speckit-constitution.

Sync Impact Report (enmienda 1.2.0, 2026-12-06)
- Cambio de versión: 1.1.1 → 1.2.0 (MINOR: se amplía materialmente una guía del principio VI)
- Principio VI(b), validación de los agentes: antes, ante una falla se corregía la especificación
  del agente y nunca el código del sistema. Ahora se corrige primero la especificación y las
  agendas, y el código solo cuando la causa demostrada es del sistema (manejo del contexto del
  modelo, reglas del motor), con su test con el proveedor falso y sin conocimiento del dominio.
  Cada corrección registra la debilidad que ataca y la métrica que la comprueba.
- Motivo: las corridas reales del 06/12 mostraron debilidades cuya causa es del sistema (el
  contexto se llena y recorta los fundamentos), no de las instrucciones. La spec 005 las trata.
- Principios sin cambios: I, II, III, IV, V, VII, VIII. Ningún principio NO NEGOCIABLE cambia.
- Plantillas dependientes: sin cambios (leen la constitución en tiempo de ejecución).
- Impacto en specs: la spec 005 (validación de agentes) verifica esta enmienda en su plan.
- Enmienda redactada por Claude a pedido del usuario, fuera de /speckit-constitution.

Sync Impact Report (enmienda 1.1.1, 2026-12-05)
- Cambio de versión: 1.1.0 → 1.1.1 (PATCH: aclaración de redacción, sin cambio de reglas)
- Principio V: las ceremonias que corren dentro de una cadena (spec 004) dejan su acta dentro de la
  carpeta de la cadena, `actas/<id_cadena>/`, junto con el resumen de la cadena. Una ceremonia
  suelta sigue en `actas/<id>/`. Decisión del usuario, para monitorear cada corrida en un solo lugar.
- Enmienda redactada por Claude a pedido del usuario, fuera de /speckit-constitution.

Sync Impact Report (enmienda 1.1.0, 2026-12-04)
- Cambio de versión: 1.0.0 → 1.1.0 (MINOR: se amplía materialmente la guía de proveedores de modelo)
- Motivo: decisión del usuario de no gastar dinero en modelos. La PC del usuario no corre modelos
  medianos en tiempo razonable; el plan Pro de Claude no incluye la API; Ollama Cloud pide crédito.
- Principios modificados:
  VI. Dos niveles de prueba: se agrega el proveedor compatible con la API de OpenAI (caso previsto:
      Google Gemini en su plan gratuito); Claude pasa a ser opcional; el experimento y la
      validación usan un único proveedor y modelo por corrida, sin costo.
  VIII. Seguridad y costo: solo planes gratuitos salvo decisión explícita del usuario; datos del
      experimento no sensibles.
- Restricciones técnicas: lista de proveedores actualizada.
- Principios sin cambios: I, II, III, IV, V, VII. Ningún principio NO NEGOCIABLE cambia.
- Plantillas dependientes: sin cambios (leen la constitución en tiempo de ejecución).
- Impacto en specs: la spec 002 (en curso) agrega el proveedor compatible con OpenAI.
- Enmienda redactada por Claude a pedido explícito del usuario, fuera de /speckit-constitution.

Sync Impact Report (ratificación 1.0.0)
- Cambio de versión: (plantilla sin completar) → 1.0.0
- Principios: todos nuevos (ratificación inicial)
  I. Agentes independientes, protocolos estándar (NO NEGOCIABLE)
  II. Permisos por rol, impuestos por el sistema (NO NEGOCIABLE)
  III. Proceso fijo, decisiones libres
  IV. Sala limpia (NO NEGOCIABLE)
  V. Trazabilidad
  VI. Dos niveles de prueba: el software y los agentes
      (reemplaza "Testeable sin depender del modelo" dentro de la misma ratificación)
  VII. Simple y por etapas
  VIII. Seguridad y costo
- Secciones agregadas: Contexto, Idioma y codificación, Restricciones técnicas,
  Flujo de trabajo, Gobernanza (la plantilla tenía 2 secciones adicionales; se agregó una tercera)
- Secciones quitadas: ninguna
- Plantillas dependientes: no se modifican (leen la constitución en tiempo de ejecución)
  ✅ .specify/templates/plan-template.md: su "Constitution Check" aplica sin cambios
  ✅ .specify/templates/spec-template.md: sin cambios
  ✅ .specify/templates/tasks-template.md: sin cambios
- Ajustes dentro de la misma ratificación (sin commit previo de la constitución):
  VI reescrito (tests del software + validación de agentes + proveedor de modelo
  falso/Ollama/Claude); VIII: límites de costo y tiempo, proveedor y modelo en `.env`;
  Restricciones técnicas: modelos Claude/Ollama/falso, Jira sin número de spec
- TODOs diferidos: ninguno
-->

# Constitución de Scrum Agéntico

## Contexto

Scrum Agéntico es un **equipo Scrum de agentes de IA** que ejecuta ceremonias en automático,
colaborando entre sí. Seis agentes independientes (Scrum Master, Product Owner, Tech Architect,
Quality Engineer y dos Developers) se comunican por **A2A** y trabajan sobre un **tablero**
expuesto como servidor **MCP**.

Hay que distinguir siempre dos mundos:

- **El sistema** (este repositorio): los agentes, el tablero, el lanzador. Lo rige esta
  constitución.
- **El producto que trabaja el equipo de agentes** (PsicoCMS): los agentes preparan su backlog;
  **nadie programa PsicoCMS en este repositorio**. Los requerimientos técnicos de PsicoCMS
  (Django, MySQL, etc.) son datos de entrada para los agentes, no restricciones de este sistema.

## Principios fundamentales

### I. Agentes independientes, protocolos estándar (NO NEGOCIABLE)

- Cada rol MUST ser un agente independiente: su propio proceso, su puerto, su Agent Card, sus
  instrucciones, su conocimiento y sus herramientas.
- Un agente MUST comunicarse con otro agente solo por **A2A**. Las llamadas a otros agentes se
  exponen al modelo como herramientas (p. ej. `consultar_po`) cuya descripción dice cuándo usarlas.
- Un agente MUST leer y modificar el tablero solo por **MCP**. Los agentes MUST NOT acceder
  directamente a la base del tablero ni a la memoria de otro agente.
- Un único programa genérico de agente MUST servir a todos los roles; cada rol es
  **configuración**, no código: `roles/<rol>/instrucciones.md`, `roles/<rol>/conocimiento/`,
  `roles/<rol>/agente.yaml`. Agregar un rol MUST NOT requerir programar.

**Razón**: el objetivo del proyecto es ver agentes que colaboran de verdad, con estándares
interoperables, no un script que reparte turnos.

### II. Permisos por rol, impuestos por el sistema (NO NEGOCIABLE)

- Las reglas de estados de las user stories (quién puede mover qué estado y cuándo) están en
  `docs/user-stories-y-estados.md` y MUST hacerse cumplir en el servidor MCP del tablero,
  validando el rol que llama.
- Una transición no permitida MUST rechazarse con un error claro; el agente recibe el error y
  sigue.
- Cada agente MUST tener habilitadas solo las herramientas de su rol (declaradas en su
  `agente.yaml`). Las instrucciones del rol MUST NOT otorgar permisos.

**Razón**: las reglas del proceso las garantiza el sistema, no la buena voluntad del modelo.

### III. Proceso fijo, decisiones libres

- La agenda de cada ceremonia (pasos, responsable de cada paso, criterios de entrada y salida,
  timebox) MUST ser un dato fijo en `ceremonias/<ceremonia>.yaml`, definido según el diseño del proceso
  (`docs/diseno.md`). El Scrum Master la sigue y MUST NOT saltear pasos.
- Dentro de cada paso, cada agente decide qué decir: puede preguntar, objetar, estimar distinto
  o negarse.
- El timebox MUST expresarse como cantidad máxima de turnos o mensajes por paso y por ceremonia;
  al alcanzarlo, el SM cierra el paso y registra lo pendiente.
- Las decisiones que cambian el tablero MUST salir del modelo como **salida estructurada** y
  validarse (esquema) antes de aplicarse.

**Razón**: un modelo probabilístico necesita un marco determinístico (el "harness") para que el
proceso sea confiable y repetible.

### IV. Sala limpia (NO NEGOCIABLE)

- Los agentes MUST acceder solo a: la entrada del experimento (`experimento/`), los documentos de
  proceso que se les den como conocimiento, la configuración de su rol y el tablero.
- Las instrucciones y el conocimiento de cada rol MUST describir solo el rol y el proceso.
  MUST NOT incluir pistas sobre el dominio de la Feature (casos borde, reglas de negocio,
  decisiones esperadas).
- MUST NOT agregarse a este repositorio especificaciones, planes, código ni constituciones de
  PsicoCMS, ni el material de comparación del experimento.

**Razón**: el resultado del equipo de agentes se compara después con un camino hecho por
humanos; cualquier pista lo invalida.

### V. Trazabilidad

- Cada ceremonia MUST dejar un **acta** en `actas/<AAAA-MM-DD_HH-MM-SS>_<ceremonia>/` con: la
  conversación completa (quién dijo qué), las decisiones, el resultado del DoR por story y los
  cambios hechos en el tablero. Las ceremonias que corren dentro de una cadena dejan su acta dentro
  de la carpeta de la cadena (`actas/<id_cadena>/`), junto con el resumen de la cadena.
- Cada agente MUST escribir en la terminal lo que dice y hace, con un color por rol, y dejar su
  propio log.
- Los logs y las actas MUST NOT contener secretos.

**Razón**: con varios procesos independientes, sin actas y logs no se puede entender ni depurar
lo que pasó.

### VI. Dos niveles de prueba: el software y los agentes

**a) Tests del software (determinísticos).** Prueban la "plomería": el tablero, las reglas de
estados y permisos, la comunicación A2A, la aplicación de decisiones al tablero, las actas.

- MUST usar un **LLM falso** con respuestas predefinidas: repetibles, rápidos y gratuitos. Los
  tests se escriben con pytest y se ejecutan con `uv run pytest`.
- Los casos de test MUST salir de los criterios de aceptación de la spec. Cada requisito
  funcional MUST tener al menos un test.
- Una tarea no está terminada si `uv run pytest` no está en verde.

**b) Validación de los agentes (probabilística).** Prueba el comportamiento: que cada agente
cumpla su rol con calidad. Sigue el marco de Validate / Agent Quality Engineering: test cases con
resultado esperado (ground truth), tipos de test (feature-based, faithfulness, role based,
consistency con N corridas, dialog flow, routing de llamadas A2A/MCP, regresión contra una línea
base) y loop de corrección.

- Cuando algo falla, MUST corregirse primero la especificación del agente (`instrucciones.md`,
  `conocimiento/`, `agente.yaml`) y las agendas de las ceremonias (`ceremonias/*.yaml`). El código
  del sistema solo se corrige cuando la causa está demostrada en el sistema y no en lo que se le
  pidió al agente (por ejemplo, cuánto texto recibe el modelo en cada turno o una regla del
  motor): en ese caso el cambio MUST llevar su test con el proveedor falso y MUST NOT agregar
  conocimiento del dominio del producto.
- Cada corrección MUST registrar qué debilidad ataca y con qué métrica se comprueba.
- MUST correr aparte, con una marca de pytest propia, y MUST NOT correr por defecto (usa modelos
  reales y puede tener costo).
- La herramienta concreta se decide en la spec de validación.

**Proveedor de modelo configurable.** El mismo código de agente MUST poder usar estos
proveedores, elegidos en `.env`:

- **Falso**: tests del software.
- **Ollama** con un modelo local: ensayos sin costo y sin conexión, con modo de razonamiento y
  tamaño de contexto configurables. El modelo depende de la PC (en la del usuario, uno de 3B a 4B).
- **Compatible con la API de OpenAI** (Chat Completions con llamadas a herramientas), configurado
  con URL base, modelo y API key. Caso previsto: **Google Gemini en su plan gratuito**. Sirve
  también para otros servicios con el mismo formato.
- **Claude** (SDK de Anthropic): opcional; tiene costo.

Los resultados del experimento y de la validación de agentes MUST obtenerse con **un único
proveedor y modelo para toda la corrida**, registrados en el acta. Por decisión del usuario, sin
costo: Gemini en su plan gratuito u Ollama local.

**Razón**: lo determinístico se prueba como cualquier software; lo probabilístico se valida con
criterios de calidad y corridas repetidas.

### VII. Simple y por etapas

- Se implementa solo lo que pide la spec actual; lo declarado fuera de alcance MUST NOT
  implementarse, ni "de paso".
- SHOULD preferirse funciones y datos (YAML, Markdown) a jerarquías de clases; las clases se usan
  solo donde un SDK lo requiera.
- Código legible, comentarios mínimos, sin abstracciones que la spec no necesite.
- No romper lo anterior: las specs cerradas MUST mantener sus tests en verde.
- Ante una ambigüedad, MUST consultarse la spec y esta constitución; si sigue la duda, se
  pregunta al usuario.

**Razón**: el sistema se construye por specs sucesivas; cada etapa tiene que quedar estable y
entendible antes de pasar a la siguiente.

### VIII. Seguridad y costo

- Los secretos (API keys de los proveedores de modelo, credenciales de Jira) MUST estar solo en
  `.env`, nunca en el código ni en git. `.env.example` lista las variables sin valores.
- Los proveedores de modelo se usan **solo en planes gratuitos**, salvo decisión explícita del
  usuario. Ningún paso del sistema ni del agente de código MUST activar facturación.
- Los datos del experimento no son sensibles: pueden enviarse a un plan gratuito que use los
  prompts para mejorar el producto. Nunca datos personales reales.
- MUST NOT usarse datos de clientes ni de empleadores. Los datos del experimento son los de
  PsicoCMS.
- Las llamadas al modelo MUST tener límites configurables (turnos por paso, tokens por respuesta)
  para acotar el costo y el tiempo de cada corrida. El proveedor y el modelo MUST configurarse
  en `.env`, no en el código.

**Razón**: cada corrida consume una API paga y maneja credenciales reales; ambas cosas tienen
que estar acotadas y fuera del código.

## Idioma y codificación

- Lo que dicen los agentes, actas, stories, criterios de aceptación, documentación y specs:
  **español**.
- Nombres de los estados de las stories: propios del sistema, en **inglés** (Draft,
  Prioritized, Refining, Ready, Committed…).
- Nombres en el código (módulos, funciones, variables, claves, tests): **español sin acentos ni
  ñ** (`periodo`, `anio`, `mover_story`).
- Nombres que impone un framework o SDK y términos técnicos sin traducción natural: inglés.
- Todo en **UTF-8** (archivos, logs, actas); Python configurado para UTF-8 en Windows.
- El agente de código se comunica con el usuario en español.

## Restricciones técnicas

- Python 3.13. Dependencias con uv (`pyproject.toml`, `uv.lock`); lint y formato con Ruff.
- A2A con el SDK oficial de Python (`a2a-sdk`, protocolo A2A 1.0). MCP con el SDK oficial de
  Python. Modelos: un LLM falso para tests; Ollama local; un proveedor compatible con la API de
  OpenAI (Google Gemini, plan gratuito); Claude vía el SDK de Anthropic (opcional).
- Tablero: primero un mock con SQLite (spec 001); después Jira.
- Todo corre en la PC del usuario (Windows, CMD, scripts de PowerShell). Los puertos de los
  agentes y del tablero se configuran en un único archivo.
- Un lanzador levanta el tablero y los seis agentes; un cliente A2A de línea de comandos permite
  hablarle al SM.

## Flujo de trabajo

- Cada funcionalidad sigue el ciclo de Spec Kit (specify → clarify → plan → tasks → analyze →
  implement), en su propia rama de git.
- El plan MUST incluir una verificación explícita contra esta constitución.
- Las dependencias nuevas se agregan con `uv add` y MUST justificarse en el plan. El agente de
  código MUST NOT instalar software del sistema.
- Al terminar una spec: `uv run pytest` en verde, prueba manual del usuario según los criterios
  de aceptación, y commit. El agente MUST detenerse para que el usuario pruebe antes de pasar a
  la siguiente spec.

## Gobernanza

- Esta constitución prevalece sobre cualquier otra práctica. Si una spec o un plan la
  contradicen, se corrige el documento o se enmienda la constitución; nunca se ignora.
- Las enmiendas las decide el usuario y se hacen con `/speckit-constitution`, con versionado
  semántico: MAJOR cuando se quita o redefine un principio; MINOR cuando se agrega un principio o
  sección o se amplía materialmente una guía; PATCH para aclaraciones y redacción.
- Cumplimiento: cada plan verifica la constitución y cada `/speckit-analyze` señala como
  críticas las violaciones de principios NO NEGOCIABLES.
- Contexto de diseño de referencia: `docs/diseno.md`.

**Versión**: 1.2.1 | **Ratificada**: 2026-11-13 | **Última enmienda**: 2026-12-08
