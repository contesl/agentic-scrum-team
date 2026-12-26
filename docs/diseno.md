# Scrum Agéntico · Diseño

Versión para el repositorio (13/11/2026). Documento de referencia para construir el sistema con Spec Kit.

## 1. Qué construimos

Un **equipo Scrum de agentes de IA** que ejecuta ceremonias **en automático, colaborando entre sí**. El usuario dispara una ceremonia (o la cadena completa) con un mensaje y observa el resultado en el tablero y en las actas. No genera nada paso a paso.

Hay dos cosas distintas y no hay que confundirlas:

| | Qué es | Stack |
|---|---|---|
| **El sistema** (este repo) | Los agentes, el tablero, el lanzador | Python. Lo demás lo define la constitución de este repo |
| **El producto que trabaja el equipo** | PsicoCMS, un CMS para una psicóloga independiente. Los agentes **no programan** PsicoCMS: solo preparan su backlog (stories, refinamiento, planificación) | Lo que el equipo de agentes recibe como requerimiento técnico (ver §6) |

## 2. Arquitectura

- **Agentes independientes.** Cada rol es un agente distinto: su identidad, sus instrucciones, su conocimiento, sus herramientas, su Agent Card, su puerto y su propio proceso.
- **A2A (Agent2Agent)** para agente ↔ agente. Las llamadas a otros agentes se exponen al modelo como **herramientas** (p. ej. `consultar_po(pregunta)`), con una descripción que dice cuándo usarlas. Cualquier agente puede hablarle a cualquiera; el SM facilita las ceremonias.
- **MCP** para agente ↔ herramientas. El **tablero** es un servidor MCP (primero un mock con SQLite, después Jira). Cada agente tiene habilitadas **solo las herramientas de su rol**: las reglas de quién mueve cada estado las hace cumplir el sistema, no la buena voluntad del agente.
- **AG-UI** (agente ↔ interfaz, para ver las ceremonias en vivo e intervenir): **mejora posterior**. Mientras tanto, cada agente escribe en la terminal lo que dice y hace (un color por rol) y cada ceremonia deja un acta.
- **Un programa genérico de agente + configuración por rol.** El programa (servidor A2A, loop con Claude, herramientas MCP/A2A) se escribe una vez y cumple el papel de una plataforma. Cada rol es una carpeta de configuración sin código: `roles/<rol>/instrucciones.md`, `roles/<rol>/conocimiento/`, `roles/<rol>/agente.yaml` (Agent Card, herramientas MCP permitidas, agentes a los que puede consultar). Cada agente corre como un proceso: `python -m agente --rol po --puerto 8001`.
- **Trigger:** un cliente A2A mínimo de línea de comandos le manda al SM, p. ej., "arrancá la Refinement" o "corré la cadena".
- **La agenda de cada ceremonia es un dato fijo** (YAML definido según el §4) que usa el SM. Dentro de cada paso, los agentes deciden qué decir (pueden preguntar, objetar o negarse).

## 3. Equipo de agentes (6)

Roles de un equipo Scrum de producto: Gestión de producto = PO · Facilitación = SM · Ejecución = Developer, Tech Architect, Quality Engineer (el Development Team incluye QE y TA; no hay rol QA separado). Sin Business Analyst: el PO absorbe sus responsabilidades.

| Agente | Responsabilidades clave |
|---|---|
| **Scrum Master** (facilitador/orquestador) | Facilita las ceremonias y las lleva por su agenda; vigila los límites de tiempo; calcula la compuerta antes de la Planning; remueve impedimentos; registra el criterio 10 del DoR |
| **Product Owner** (absorbe BA) | Define qué se construye y por qué; decide y puede decir que no. Escribe y prioriza las stories con sus criterios de aceptación; conduce Story Writing, Prioritization, Refinement y la parte de qué y por qué de la Planning; resuelve dudas de negocio |
| **Tech Architect** | Escribe los fundamentos técnicos del producto (Paso 0); diseño técnico desde la Feature; registra el criterio 7 del DoR |
| **Quality Engineer** | Define el enfoque de pruebas; estima según criterios de aceptación; registra los criterios 5 y 8 del DoR |
| **Dev Ana** (Developer) | Rápida y optimista: tiende a estimar bajo, propone soluciones simples, empuja a avanzar |
| **Dev Bruno** (Developer) | Cauteloso: estima más alto, pregunta por casos borde, dependencias y riesgos técnicos |

Capacity sin historia: 4 miembros de ejecución (2 Devs + QE + TA) × 8 SP = 32 SP; reservar 20–25%. PO y SM no cuentan.

## 4. Proceso (diseño propio, basado en prácticas Scrum habituales)

Sin Business Analyst: el PO asume su responsabilidad en Story Writing y Refinement. Story Writing es un grupo chico: PO + Tech Architect + QE. Quién participa en cada ceremonia lo declara su agenda (`ceremonias/*.yaml`). Las Features entran como input desde el nivel de producto.

### Alcance del MVP: preparación del backlog → Sprint Planning
```
Feature (entrada del experimento) + requerimientos técnicos dados
  → Paso 0: Fundamentos técnicos (TA escribe la constitución del producto; QE aporta testing; PO valida no funcionales)
  → Story Writing            #1 (PO + TA + QE)            → stories en Draft
  → Prioritization       #1 (PO)                           → Draft → Prioritized / Dropped; Priority
  → Backlog Refinement #1 (PO conduce; SM + Dev Team acuerdan)
        → Prioritized → Refining → Ready (si cumple DoR)
  → Story Writing            #2                            ← corrige lo que quedó Refining
  → Prioritization #2
  → Backlog Refinement #2 (entran nuevas Prioritized + las que siguen Refining)
  → Compuerta (SM): > 90% de las candidatas en Ready
       si no se cumple: la Planning arranca con lo Ready y el SM le avisa al PO qué falta
  → Sprint Planning (pull)                                  → Ready → Committed
```
Fuera del MVP: Daily, Demo, Review, Retro.

### Definición de cada paso
- **Story Writing:** grupo chico detalla stories; primer borrador de descripción y AC; diseño de bajo nivel a partir del diseño de alto nivel de la Feature.
- **Prioritization:** el PO arma prioridades iniciales, derivadas de la prioridad de las Features.
- **Backlog Refinement:** esfuerzo de equipo para llegar al DoR; refinar descripción, AC y tamaño. Agenda: (1) PO presenta candidatas; (2) el equipo ajusta el pool; (3) por story: discutir, estimar (planning poker, SP), dividir si hace falta, PO aclara AC, dependencias, action items, riesgos. Salida: Ready solo con DoR; estimadas y repriorizadas; dependencias y riesgos con mitigación. INVEST, slicing.
- **Sprint Planning:** entrada: backlog priorizado, DoR y DoD, > 90% de candidatas Ready, capacity, dependencias. Agenda: objetivo y stories (PO) → preguntas → capacity → estimar y decidir cuánto entra → acordar Sprint Goal y Sprint Backlog. Salida: Sprint Goal comprometido, SP ≤ capacity, riesgos y dependencias registrados. Una story sin DoR solo entra si el equipo confía en llegar al DoD. Sistema pull: el equipo toma, el PO no empuja.

### La cadena (spec 004)
La cadena corre dentro del SM los nueve eslabones de `ceremonias/cadena.yaml`, uno tras otro: Fundamentos técnicos, Story Writing #1, Prioritization #1, Refinement #1, Story Writing #2, Prioritization #2, Refinement #2, Sprint Planning y la retrospectiva de la preparación (desactivable; spec 010). Cada eslabón es una agenda que corre el motor de la spec 003; la vuelta 2 de Story Writing y de Prioritization usa la misma agenda con otra entrada (`segunda_vuelta`). Un eslabón que termina completo, por timebox o sin candidatas no corta la cadena; uno interrumpido sí.

**Aprobación humana (spec 009).** El eslabón del Sprint Planning viene marcado `requiere_aprobacion: true` en `ceremonias/cadena.yaml`: la cadena se detiene antes de correrlo, en el estado `esperando_aprobacion`, hasta que una persona aprueba (`equipo cadena aprobar`) o rechaza (`equipo cadena rechazar "<motivo>"`). Es supervisión humana por diseño (artículo 14 del EU AI Act; GOVERN 2 y MANAGE 2 del NIST AI RMF). Mientras espera no usa el modelo y deja en el resumen las candidatas y la compuerta. Rechazar deja la cadena cortada con el motivo; `continuar` abre una espera nueva. La decisión la escribe `tablero.admin` en el historial a nombre del usuario, una sola vez por espera. Sin la marca, la cadena corre sin pausa. `equipo cadena` sale con 0 si terminó bien, 3 si espera aprobación y 1 en el resto.

- **Contexto de los turnos:** lo arma el código, no el modelo. Cada agenda declara los bloques que necesita (Features, requerimientos técnicos, fundamentos, backlog, lo que falta del DoR, compuerta, sprint) y, si pasan `MAX_CARACTERES_CONTEXTO`, se recortan en este orden: Features, requerimientos técnicos y fundamentos.
- **Compuerta:** la calcula el motor antes del Planning desde el tablero: candidatas (no Dropped) en Ready, y se cumple con más del umbral (90 %). Si no se cumple, el Planning corre igual con lo que está Ready y el SM le dice al PO qué falta.
- **Capacity y pull:** `floor(integrantes × puntos × (100 − reserva) / 100)` (4 × 8 con 25 % de reserva da 24). El Dev Team toma stories con una línea `Tomo: US-n`; el motor valida cada una contra el estado, los story points y lo que queda de capacity antes de pedir que se registre. El tablero no impide superar la capacity: el control es previo.
- **Máximo de stories nuevas:** lo aplica el agente (metadata `max_stories_nuevas`): las `crear_story` de más no llegan al tablero.
- **Continuación:** el estado se guarda en `actas/<id>_cadena/cadena.json` después de cada eslabón. Si la cadena se corta (cuota diaria del proveedor: `max_fallidos_seguidos` turnos seguidos sin respuesta, o `--detener`, o el SM se cerró) se continúa al día siguiente desde el primer eslabón no terminado; el interrumpido se vuelve a correr completo en una corrida nueva. La entrada (requerimientos y configuración) queda fija por corrida.
- **Resultado y estados (spec 009):** al terminar, la cadena comprueba su resultado con cinco comprobaciones (el sprint lo creó ella, sus stories son de sus Features, lo comprometido no pasa la capacity, hay al menos una story comprometida y ninguna acción fue rechazada por identidad); si alguna falla, queda `terminada_con_observaciones`. Los estados son `en_curso`, `esperando_aprobacion`, `cortada`, `terminada`, `terminada_con_observaciones` y `descartada`.
- **Integridad (spec 009):** cada entrada del historial lleva el hash de su contenido encadenado con el de la anterior; al cerrar la cadena, `cadena.json` guarda la huella de cada archivo de acta y un ancla del historial. Detecta alteraciones, no las impide.
- **Marca:** cada `acta.md` y cada `resumen.md` empiezan con una marca de contenido generado por IA, con el proveedor y el modelo.
- **Acta de la cadena:** `resumen.md` (evolución del backlog, compuerta, sprint, lo pendiente y los tramos) y `cadena.json`, con datos del tablero; cada eslabón deja su acta de la spec 003 dentro de la carpeta de la cadena.
- **Comandos:** `uv run python -m equipo cadena iniciar --requerimientos <archivo> [--stories N]`, `cadena continuar`, `cadena descartar`, `cadena aprobar`, `cadena rechazar "<motivo>"` y `cadena --detener`; y para comprobar que nada se alteró, `equipo verificar <id_cadena>` y `tablero.admin verificar`. La Feature se carga antes con `uv run python -m tablero.admin cargar-feature <archivo>`. `cadena` no es una ceremonia: no se dispara con `equipo ceremonia`. Las ceremonias nuevas (`fundamentos`, `story-writing`, `prioritization`, `planning`) también se pueden disparar sueltas.

### Validación de los agentes (spec 005)
- **Medición:** `uv run python -m equipo medir <id_cadena> [--contra <id_base>]` lee las actas, sin modelo ni tablero. M1 decisiones registradas en el tablero; M2 stories con escenarios de error o límite; M3 variedad de los motivos del DoR no cumplido; M4 registros casi iguales; M5 respuestas cortadas y contexto recortado; M6 segunda ronda entre las stories no unánimes; M7 preguntas abiertas al final. M2 y M4 son aproximaciones por palabras y similitud.
- **Metas:** fijas en M1 (≥ 1 por story refinada) y M5 (= 0); las demás son relativas a la corrida de referencia. Entre varias corridas, si los rangos de los dos lados se solapan la conclusión es "no se distingue".
- **Se endurece el cómo, no el qué:** las correcciones fijan pasos, verificaciones y registros (agendas, instrucciones, motor); lo que se decide sigue siendo de los agentes.
- **Segunda ronda:** en el Refinement se abre ante cualquier diferencia de estimación (`segunda_ronda_desde: 1`).
- **Historial:** el agente le muestra al modelo las últimas `MAX_ENTRADAS_HISTORIAL` entradas (6) del historial de `ver_story`; el resto se pide con `ver_historial`.
- **Fundamentos:** Story Writing y Refinement terminan, antes del Cierre, con el paso Actualizar fundamentos. El Cierre de una ceremonia que escribe el documento ve la versión más reciente.

Formato de user story, campos y estados: ver `docs/user-stories-y-estados.md`.

## 5. Definition of Ready y Definition of Done

### DoR (10 criterios, todos bloqueantes)
| # | Criterio | Quién lo valida en la Refinement |
|---|---|---|
| 1 | Está escrita como user story (rol, acción, valor) | PO la escribe, SM chequea |
| 2 | Tiene prioridad definida en el backlog | Sale de Prioritization |
| 3 | El valor de negocio está explicado y el equipo lo entiende | PO explica, Devs confirman |
| 4 | Está estimada y cabe en un sprint | Dev Team (planning poker); si es grande → slicing |
| 5 | Los criterios de aceptación son claros y verificables | QE |
| 6 | Las dependencias externas están identificadas | Devs + Tech Architect |
| 7 | Existe un enfoque técnico de alto nivel | Tech Architect |
| 8 | El equipo sabe cómo probarla | QE |
| 9 | El equipo sabe cómo mostrarla en la Review | Devs + PO |
| 10 | Hay personas disponibles para trabajarla | SM |
Cada criterio se registra como cumplido / no cumplido con motivo; el acta le dice al PO qué corregir en la segunda vuelta.

### DoD
Criterios de referencia: funcionalidad completa y criterios de aceptación cumplidos · calidad (tests unitarios, de integración y de sistema; revisión de código; sin bugs críticos; regresión) · aprobación del PO · documentación · listo para desplegar (configuración, plan de vuelta atrás, probado en un entorno de prueba) · seguridad (datos sensibles protegidos) · cierre final (Done en el tablero). En el MVP se usa como referencia (estimación del QE, regla de la story sin DoR).

## 6. El experimento

- **Input:** `experimento/spec-001-entrada.md`, **tal cual, como una Feature**. No se reescribe ni se divide de antemano: el PO decide cómo convertirla en stories. Trae preguntas marcadas `[NEEDS CLARIFICATION]`: las decide el PO.
- **Requerimientos técnicos dados al equipo de agentes** (para el Paso 0): Python + Django + MySQL; tests obligatorios; pytest; Selenium para E2E; registro de evidencia de cada ejecución de tests (estos últimos los baja el QE). El código se construye nuevo, pero la entrada dice que los datos ya existen en la base de la versión anterior y deben respetarse. El TA no recibe el esquema: si lo necesita, lo levanta como pregunta o riesgo.
- **Después** se compara el resultado contra un camino anterior hecho por humanos con Spec Kit. **Ese material de comparación no está en este repositorio a propósito.**

### Sala limpia (obligatorio)
- Los agentes **solo** ven: la entrada, los documentos de proceso (ceremonias, RACI, calendario, DoR/DoD, formato y estados de stories) y las descripciones de roles.
- Las instrucciones de cada rol (`roles/<rol>/instrucciones.md`) describen **solo el rol y el proceso**. **Prohibido** incluir pistas del dominio de la Feature (casos borde, reglas de negocio, decisiones esperadas): las tiene que descubrir el equipo.
- No agregar a este repositorio especificaciones, planes ni código de PsicoCMS.

## 7. Construcción con Spec Kit

Un solo repo. Specs previstas:
1. **001** Tablero como servidor MCP + mock SQLite (stories, estados, transiciones con permisos por rol).
2. **002** Programa genérico de agente A2A + lanzador (Agent Card, recibe y responde mensajes).
3. **003** Ceremonia mínima: SM + un agente conversando.
4. **004** Cadena completa con los 6 agentes (Paso 0 → Writing → Prioritization → Refinement ×2 → Planning).
5. **005** Validación de los agentes (fase Validate: test cases con ground truth, consistency, role based, dialog flow, routing, regresión).
6. **006** Calidad del equipo (`specs/006-calidad-equipo`).
7. **008** Identidad por agente (`specs/008-identidad-agentes`): cada agente prueba quién es con una clave generada al levantar el equipo. Es la primera spec de la etapa 2 de gobierno (`docs/gobierno-ia.md`).

Orden de la hoja de ruta (a partir de la 007):
- **007** Desarrollo del sprint, Daily y aceptación (entrada escrita, en pausa desde el 21/12).
- **010** Retrospectiva de la preparación (`specs/010-retrospectiva-preparacion`): el equipo revisa cómo trabajó y propone mejoras; la persona decide. Hecha; en su única corrida real el equipo no propuso cambios (`docs/informe-validacion.md`).
- **Review/Demo/Retro del sprint**, en el segundo kit (sin número todavía: la 008 pasó a ser la identidad por agente, así que la numeración del segundo kit corre; se asigna al escribir su entrada).
- **Entrada variable de Features** (sin número todavía): el equipo acepta una o más Features como entrada (hoy es una sola, F-1).
  - Pregunta abierta: ¿cómo se reparte la capacity entre Features?
  - Pregunta abierta: ¿cómo se divide la ejecución con la cuota diaria?
- **Feature verificada y decisiones trazables** (sin número todavía): verificación de la Feature por agentes al inicio, origen de cada decisión (Feature o equipo) en el documento de decisiones, validación del SM contra el texto de la Feature antes del cierre, informe de preguntas y decisiones del equipo para la persona, y una métrica nueva de trazabilidad (sin número asignado). No requiere cambios en el tablero.
- **009** Controles de gobierno (`specs/009-controles-de-gobierno`): historial y actas a prueba de alteraciones, falla silenciosa, aprobación humana antes del Sprint Planning y entrada maliciosa. Hecha.
- **Segundo sprint con velocidad** (sin número todavía).
- **Jira** (proyecto nuevo; Feature = Epic; sin número).
- **011** Backlog legible y vitrina.
- **AG-UI** (sin número).

Proveedores de modelo (configurables en `.env`): LLM falso para los tests del software · Ollama `qwen3:8b` para ensayos de punta a punta sin costo · Claude para la validación de los agentes y el experimento.

### Idioma y codificación (mismo criterio que psicocms-py)
| Capa | Idioma |
|---|---|
| Lo que dicen los agentes, actas, stories, AC, documentación, specs | Español |
| Nombres de los estados de las stories | Propios del sistema, en inglés (Draft, Prioritized, Refining, Ready…) |
| Nombres en el código (módulos, funciones, variables, claves, tests) | Español **sin acentos ni ñ** (`periodo`, `anio`, `mover_story`) |
| Nombres que impone un framework o SDK, y términos técnicos sin traducción natural | Inglés (`models.py`, Agent Card, story points, sprint) |
Todo en **UTF-8** (archivos, logs, actas); Python configurado para usar UTF-8 en Windows.

Principios a considerar para la constitución del sistema: los agentes solo se hablan por A2A y solo tocan datos por MCP; cada agente tiene solo los permisos de su rol; la agenda es fija y el modelo decide dentro de cada paso; las salidas del modelo que cambian el tablero son estructuradas y se validan; toda ceremonia deja un acta; dos niveles de prueba (tests del software con LLM falso + validación de los agentes al estilo Validate); proveedor de modelo configurable (falso / Ollama / Claude); sala limpia; secretos solo en `.env`; nunca datos de clientes.

## Límites declarados

La capacity de la Sprint Planning (8 puntos por persona en un sprint de 10 días, con 25 % de reserva) es una convención de equipo humano. Sirve para probar que los agentes razonan con una restricción de capacidad, pero no está calibrada contra lo que un equipo de agentes puede entregar, porque el equipo llega hasta la Sprint Planning y no hay desarrollo ni historia que la respalde. Con agentes que desarrollan, la capacity se deriva de la velocidad medida y el límite pasa a ser la cuota de pedidos al modelo.

**Esquema human in the lead.** La persona marca la dirección: escribe la Feature y los requerimientos técnicos, decide cuándo correr la cadena y gestiona la cuota, lee actas y métricas, y corrige instrucciones y agendas. Es responsable del resultado. Los agentes son autónomos dentro de las ceremonias, incluido el PO; la única pausa humana en el medio es la aprobación antes del Sprint Planning, que viene activada y se puede desactivar. La Feature es la única entrada que llega de afuera y su calidad condiciona todo lo que sigue.
