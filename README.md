[Español](README.md) · [English](README.en.md)

<div align="center">

# 🤖 Scrum agéntico

**Un equipo Scrum de seis agentes de IA independientes que prepara un sprint de punta a punta.**
Conversan por A2A, trabajan sobre un tablero MCP y dejan un acta de cada ceremonia.

</div>

**Gobierno por diseño para agentes de IA.** Los controles que importan no dependen del modelo: el tablero impone los permisos de cada rol, cada agente prueba su identidad con una clave, una persona aprueba antes de que el equipo comprometa el sprint y decide sobre las mejoras que el equipo propone, el historial detecta si alguien lo alteró, y una Feature con instrucciones maliciosas no cambia el sistema aunque un modelo las obedezca. Esos controles están mapeados a Responsible AI, al NIST AI RMF, al EU AI Act y a las listas de riesgos de OWASP para LLM y agentes, con pruebas automáticas en el CI y las brechas a la vista. Es una autoevaluación, no una certificación: ver la [matriz de gobierno](docs/gobierno-ia.md) y el [mapeo a OWASP](docs/seguridad-owasp.md). <!-- ataques: 2026-12-28_13-23-15 -->En una batería de 48 ataques contra el sistema real, sin modelo, no se escapó ninguno: 45 los frenó un control duro con registro y 3 el protocolo, sin registro<!-- /ataques -->. Determinar el cumplimiento es una decisión humana, de quien audita: este mapeo la informa, no la toma.

<div align="center">

![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![A2A](https://img.shields.io/badge/protocolo-A2A-6f42c1)
![MCP](https://img.shields.io/badge/tablero-MCP%20%2B%20SQLite-0b7285)
![Spec Kit](https://img.shields.io/badge/construido%20con-Spec%20Kit-24292f)
![CI](https://github.com/contesl/agentic-scrum-team/actions/workflows/ci.yml/badge.svg)
![Tests](https://img.shields.io/badge/tests-2000%2B-2da44e)
![Licencia](https://img.shields.io/badge/licencia-MIT-blue)

[Vitrina](#-vitrina) · [Qué es](#-qué-es) · [Caso de prueba](#-el-caso-de-prueba-qué-entra-y-qué-sale) · [Cómo fluye](#-cómo-fluye) · [Arquitectura](#-arquitectura) · [Inicio rápido](#-inicio-rápido) · [Resultados](#-resultados-de-la-validación) · [Gobierno y seguridad](#️-gobierno-y-seguridad-responsible-ai-nist-ai-rmf-eu-ai-act-y-owasp) · [Límites](#-límites-declarados) · [Hoja de ruta](#-hoja-de-ruta)

</div>

## 🔍 Vitrina

Lo que conviene abrir primero. Los ejemplos salen de una corrida real: la cadena `2026-12-29_12-33-11_cadena`, que va de los fundamentos al Sprint Planning y termina con la retrospectiva.

### Recorrido de cinco minutos para revisores

Un minuto por paso.

| Paso | Qué ver | Enlace |
|---|---|---|
| 1 | Qué produjo el equipo: el backlog de la cadena de ejemplo, con sus stories, su DoR y el sprint | [`backlog.md`](actas/2026-12-29_12-33-11_cadena/backlog.md) |
| 2 | Dónde decidió una persona: la aprobación antes del Sprint Planning y la propuesta de la retrospectiva que una persona descartó, con su motivo | [`resumen.md`](actas/2026-12-29_12-33-11_cadena/resumen.md) y [`decisiones.json`](actas/2026-12-29_12-33-11_cadena/decisiones.json) |
| 3 | Cómo se mapea a los marcos: la matriz de gobierno, con evidencia por fila | [`docs/gobierno-ia.md`](docs/gobierno-ia.md) |
| 4 | Qué riesgos quedan abiertos | [`docs/registro-de-riesgos.md`](docs/registro-de-riesgos.md) |
| 5 | Que funciona hoy: las pruebas corren en una máquina limpia | [Flujo del CI](https://github.com/contesl/agentic-scrum-team/actions/workflows/ci.yml) |

### Y después

| Qué | Para qué |
|---|---|
| [Acta del Backlog Refinement](actas/2026-12-29_12-33-11_cadena/2026-12-29_12-35-08_refinement/acta.md) | La conversación del equipo al estimar y verificar el DoR, turno por turno |
| [Acta de la retrospectiva](actas/2026-12-29_12-33-11_cadena/2026-12-29_12-52-21_retrospectiva/acta.md) | La propuesta del equipo, con su evidencia |
| [Ficha del sistema](docs/ficha-del-sistema.md) | Finalidad, usos fuera de alcance, modelos, instrucciones de uso y límites |
| [Informe de validación](docs/informe-validacion.md) | Qué se midió, cómo y qué mejoró |
| [Resultado de la batería de ataques](ataques/2026-12-28_13-23-15/resultado.md) | Cada ataque, qué regla lo frenó y dónde quedó registrado, medido sin modelo y sin cuota |
| [Mapeo a OWASP](docs/seguridad-owasp.md) | Los riesgos de las listas de OWASP para LLM, agentes y MCP, uno por uno: qué los trata, con qué evidencia y qué queda abierto |

**Con una corrida propia**, abrí en `actas/<id_de_la_cadena>/` el `resumen.md` y el `backlog.md`, y mirá las propuestas con `uv run python -m equipo propuestas ver <id_de_la_cadena>`. Para armar el backlog de una cadena anterior: `uv run python -m equipo backlog <id_de_la_cadena>`. No usa el modelo ni gasta cuota.

## 🌐 En pocas palabras · At a glance

| | Español | English |
|---|---|---|
| **Qué es · What** | Un equipo Scrum de seis agentes de IA independientes (SM, PO, Tech Architect, QE y dos desarrolladores con personalidades distintas) que prepara un sprint de punta a punta: de una Feature a un sprint comprometido. | A Scrum team of six independent AI agents (SM, PO, Tech Architect, QE and two developers with different personalities) that prepares a sprint end to end: from a Feature to a committed sprint. |
| **Cómo · How** | Los agentes conversan por A2A, trabajan sobre un tablero MCP (SQLite) con permisos por rol y dejan un acta de cada ceremonia. | Agents talk over A2A, work on a shared MCP board (SQLite) with role-based permissions, and leave minutes of every ceremony. |
| **Medición · Measurement** | `equipo medir` mide el proceso de los agentes (no su resultado) para comparar corridas antes y después de cada corrección. | `equipo medir` measures the agents' process (not their output) to compare runs before and after each fix. |
| **Gobierno · Governance** | Mapeado a Responsible AI, NIST AI RMF 1.0 (con su perfil de IA generativa), los requisitos de construcción del EU AI Act y las listas de riesgos de OWASP para LLM, agentes y MCP. Una batería de ataques contra el sistema real, sin modelo ni cuota, mide si los controles frenan. Autoevaluación con evidencia por fila y brechas a la vista, verificada en el CI. | Mapped to Responsible AI principles, the NIST AI RMF 1.0 (with its Generative AI Profile), the EU AI Act build requirements and the OWASP risk lists for LLMs, agents and MCP. An attack battery against the real system, with no model and no quota, measures whether the controls hold. Self-assessment with evidence for every row and gaps in plain sight, checked in CI. |
| **Construcción · Built with** | Spec-Driven Development (Spec Kit y Claude Code), Python. | Spec-Driven Development (Spec Kit and Claude Code), Python. |
| **Alcance · Scope** | Primer kit, hasta el Sprint Planning. Un segundo kit, con las ceremonias restantes, está en preparación. | First kit, up to Sprint Planning. A second kit, with the remaining ceremonies, is in preparation. |
| **Idioma · Language** | Casi toda la documentación está en español. Hay versión en inglés del README, de la guía y de los documentos de gobierno y seguridad: [`README.en.md`](README.en.md). | Most documentation is in Spanish. The README, the guide and the governance and security documents also exist in English: [`README.en.md`](README.en.md). |

---

## 🎯 Qué es

Un proyecto de aprendizaje sobre IA generativa: ¿puede un equipo de agentes **independientes** hacer el trabajo de preparación de un sprint, y cómo se mide si lo hace bien?

- **Seis agentes, seis procesos.** Cada rol es un agente distinto, con su identidad, instrucciones, conocimiento y permisos.
- **Ceremonias como datos.** Cada ceremonia es una agenda en YAML que sigue un motor genérico. El Scrum Master la facilita y los agentes deciden qué decir dentro de cada paso.
- **Todo deja huella.** Cada ceremonia y cada cadena producen un acta legible (`.md`) y estructurada (`.json`).
- **Se mide el *cómo*, no el *qué*.** `equipo medir` calcula métricas leyendo solo las actas, para comparar corridas antes y después de cada corrección.

> [!IMPORTANT]
> **Alcance honesto.** El equipo llega hasta el comienzo del desarrollo: parte de una Feature y termina con un sprint planificado (con goal y capacity) y sus stories comprometidas. **No ejecuta el sprint** (no hay Daily, desarrollo, pruebas ni Review) y los agentes **no programan** el producto. Este repositorio es el **primer kit**: estamos preparando un **segundo kit** que continúa con las ceremonias restantes (Daily, desarrollo del sprint, Review y Retrospectiva del sprint). Ver [Límites declarados](#-límites-declarados).

## 🧪 El caso de prueba: qué entra y qué sale

El equipo trabaja sobre un **producto ficticio**: una aplicación web para una psicóloga independiente, con su agenda, sus citas y un panel privado. Nadie programa ese producto en este repositorio: los agentes solo preparan su backlog.

**Lo que entra** (carpeta [`experimento/`](experimento/)):

- **Una Feature**, escrita por la persona: *"Disponibilidad y citas en el panel de la psicóloga"*. Pide configurar la disponibilidad semanal, gestionar vacaciones y administrar citas sin solapamientos, con reglas y ejemplos concretos, y deja dos preguntas abiertas a propósito para que el equipo las resuelva.
- **Los requerimientos técnicos** de la organización: Python, Django, MySQL, pruebas con pytest y Selenium, y evidencia de cada ejecución de pruebas.

**Lo que sale**, por ejemplo en la corrida del 24/12/2026 desde un clon limpio de este repositorio:

| Story | Título | Story points |
|---|---|---|
| US-1 | Configurar la disponibilidad semanal | 5 |
| US-2 | Gestionar vacaciones y paradas de agenda | 3 |
| US-3 | Gestionar citas en el panel | 5 |

Las tres llegaron a Ready con su DoR verificado y quedaron comprometidas en el Sprint 1 (13 de 24 puntos de capacity), con este goal: *"Implementar la configuración de disponibilidad semanal, la gestión de vacaciones y la administración de citas en el panel de la psicóloga con soporte de solapamientos y pruebas automatizadas"*. Además quedan el documento de fundamentos técnicos, el resumen de la cadena y un acta por ceremonia.

Para probar con otro producto, se escribe otra Feature con el mismo formato y se carga con `tablero.admin cargar-feature`.

## 🔄 Cómo fluye

Entra una **Feature** y salen **stories comprometidas en un sprint**, pasando por nueve ceremonias en cadena. La persona interviene dos veces: aprueba antes del Sprint Planning y, al final, decide sobre las mejoras que propone el equipo.

```mermaid
flowchart TB
    F([Feature + requerimientos técnicos]) --> A
    subgraph CER[Ceremonias]
    A[Fundamentos técnicos]
    A --> B[Story Writing #1]
    B --> C[Prioritization #1]
    C --> D[Backlog Refinement #1]
    D --> E[Story Writing #2]
    E --> G[Prioritization #2]
    G --> H[Backlog Refinement #2]
    H --> I{{Compuerta del SM<br/>más del 90 % Ready}}
    I --> AP{{La persona aprueba}}
    AP --> J[Sprint Planning<br/>sistema pull]
    J --> K([Sprint con goal<br/>stories en Committed])
    K --> R[Retrospectiva de la preparación<br/>el equipo propone]
    end
    R --> D2{{La persona aprueba<br/>o descarta}}
    D2 -. "cambio aplicado a mano" .-> IA[(Instrucciones y agendas<br/>del equipo)]
    IA -- "guían" --> CER
```

| Ceremonia | Entrada | Salida |
|---|---|---|
| Fundamentos | Feature y requerimientos técnicos | Decisiones de base y preguntas con dueño |
| Story Writing | Feature y fundamentos | Stories en `Draft` |
| Prioritization | Stories en `Draft` | Stories en `Prioritized` (o `Dropped`) |
| Backlog Refinement | Stories en `Prioritized` | Stories en `Ready`: Definition of Ready, criterios y estimación por planning poker |
| Sprint Planning | Stories `Ready`, capacity y prioridad | Sprint con goal y stories en `Committed` |
| Retrospectiva de la preparación | Resumen de la cadena, métricas y observaciones | Hasta 3 propuestas de mejora, pendientes de decisión |

### 🔁 El ciclo de mejora (PDCA)

Con la retrospectiva el proyecto cierra el **ciclo PDCA** (planificar, hacer, verificar, actuar): lo que se aprende de una corrida vuelve a las instrucciones y agendas de la siguiente.

| Etapa (PDCA) | Qué es en este proyecto |
|---|---|
| Plan (planificar) | Specs con Spec Kit, agendas de las ceremonias, Feature de entrada y Sprint Planning |
| Do (hacer) | La cadena de ceremonias que corre el equipo |
| Check (verificar) | La medición, la verificación de integridad, las observaciones de falla silenciosa y la lectura de las actas |
| Act (actuar) | **La retrospectiva**: el equipo propone mejoras y la persona aprueba cuáles se aplican |

En la etapa Act **el equipo propone y la persona decide**. Cada propuesta dice qué problema vio, en qué se apoya, qué cambiaría y en qué archivo. Aprobarla solo registra la decisión: el sistema no edita nada, la persona aplica el cambio.

```bash
uv run python -m equipo propuestas ver <id_de_la_cadena>
uv run python -m equipo propuestas aprobar <id_de_la_cadena> P1
uv run python -m equipo propuestas descartar <id_de_la_cadena> P2 "<motivo>"
```

Es una retrospectiva **de la preparación**, no la del sprint: el equipo todavía no construye ni hace Review. En sus cinco corridas con un modelo real el equipo propuso cero cambios (26/12), uno (27/12), uno (29/12), dos (30/12) y uno (31/12). La del 27/12 se apoyaba en una falsa alarma de una métrica; la del 29/12, en señales reales, pero atribuyó mal la evidencia y una persona la descartó. En la del 30/12, la primera con la spec 015 (detalle de las señales y control de evidencia), las dos propuestas tuvieron evidencia que coincide y una persona las aprobó, pero ninguna coincide con una debilidad conocida con evidencia de actas (M9.a = 0), ninguna citó la señal más fuerte (M1 = 0) y M1 y M2 empeoraron en esa corrida, por una causa que no está en la spec: la ceremonia propone mejor sustentado, pero todavía no mostró que detecte debilidades. En la del 31/12, la primera que midió los cambios aprobados (M2 y M3 volvieron a su meta, sin poder separarse de la variación del modelo en una sola corrida), la propuesta única la frenó la regla «evidencia no coincide» —atribuía a un rol registros que eran de otro— y una persona la descartó; M1 = 0 se repitió ([informe](docs/informe-validacion.md)). Para desactivarla, se comenta su línea en [`ceremonias/cadena.yaml`](ceremonias/cadena.yaml).

## 🏗️ Arquitectura

```mermaid
flowchart TB
    OP([Operador]) -- "equipo cadena iniciar" --> SM
    subgraph Equipo["Seis agentes (un proceso cada uno)"]
        SM[Scrum Master<br/>facilita]
        PO[Product Owner]
        TA[Tech Architect]
        QE[Quality Engineer]
        DA[Dev Ana<br/>optimista]
        DB[Dev Bruno<br/>cauteloso]
    end
    SM <-. "A2A" .-> PO
    SM <-. "A2A" .-> TA
    SM <-. "A2A" .-> QE
    SM <-. "A2A" .-> DA
    SM <-. "A2A" .-> DB
    Equipo -- "MCP, permisos por rol" --> T[(Tablero MCP<br/>SQLite)]
    SM --> ACTAS[/Actas .md y .json/]
    ACTAS --> M[equipo medir<br/>métricas M1 a M9]
```

- **A2A** (Agent2Agent) para agente ↔ agente. **MCP** para agente ↔ tablero.
- **Permisos por rol.** El tablero hace cumplir quién puede mover cada estado; no depende de la buena voluntad del agente.
- **Un programa genérico, un rol por carpeta.** El agente se escribe una vez; cada rol es configuración en `roles/<rol>/` (instrucciones, conocimiento y `agente.yaml`), sin código propio.

### 👥 El equipo

| Agente | Qué hace |
|---|---|
| **Scrum Master** | Facilita las ceremonias, calcula la compuerta, remueve impedimentos |
| **Product Owner** | Qué se construye y por qué; escribe y prioriza stories con sus criterios de aceptación |
| **Tech Architect** | Fundamentos técnicos, diseño de alto nivel |
| **Quality Engineer** | Enfoque de pruebas, criterios verificables, estimación |
| **Dev Ana** | Rápida y optimista: tiende a estimar bajo y a empujar |
| **Dev Bruno** | Cauteloso: estima más alto y pregunta por casos borde y riesgos |

### 🧭 Human in the lead

La persona marca la dirección y es responsable del resultado; los agentes son autónomos dentro de las ceremonias, incluido el PO. Hay una sola pausa humana en el medio, y viene activada: **la cadena se detiene antes del Sprint Planning hasta que una persona aprueba** (ver [Inicio rápido](#-inicio-rápido)).

| La persona | Los agentes |
|---|---|
| Escribe la **Feature** y los requerimientos técnicos | Deciden dentro de cada ceremonia |
| Decide cuándo correr y gestiona la cuota | Registran en el tablero lo que no está en la Feature como pregunta o riesgo |
| **Aprueba o rechaza** antes del Sprint Planning | Dejan un acta de cada ceremonia |
| Lee actas y métricas, y verifica que no se alteraron | |
| Corrige instrucciones y agendas | |

La Feature es la **única entrada que llega de afuera**, y su calidad condiciona todo lo que sigue.

## 🚀 Inicio rápido

**Plataforma: Windows.** Es donde se desarrolló y donde se prueba: en cada cambio, GitHub Actions instala el proyecto desde cero en una máquina Windows limpia, revisa el estilo, corre todas las pruebas y la demo de abajo. Otros sistemas no están probados.

**Requisitos:** Python 3.13+ y [uv](https://docs.astral.sh/uv/). Los puertos 8000 a 8006 y 8100 tienen que estar libres.

**Costo cero.** Todo lo que hay acá está pensado para no gastar nada: la demo no usa ningún modelo real, Ollama corre en tu máquina y Gemini tiene un plan gratuito (no hace falta activar facturación). El proyecto no depende de un proveedor: el modelo se elige en `.env` entre un modelo falso para pruebas, Ollama, cualquier servicio con API compatible con OpenAI (por defecto Gemini) o Claude, que sí tiene costo. Si usás un proveedor pago, el costo corre por tu cuenta.

### 1. Ver el equipo andar, sin clave

```bash
uv sync
uv run python scripts/demo_sin_clave.py
```

Tarda un par de minutos. Corre los seis agentes con un modelo falso que contesta con respuestas escritas de antemano, en una carpeta temporal: no toca tu `.env` ni tus datos. Muestra la cadena completa, incluido un corte como si se agotara la cuota diaria y su continuación, la aprobación antes del Sprint Planning (el script la da con el comando) y termina con el resumen del sprint armado. Los textos son de prueba: sirve para ver el proceso, no la calidad de un modelo.

### 2. Atacar el sistema, sin clave ni cuota

```bash
uv run python -m equipo atacar
```

Ejecuta la batería de ataques (`validacion/ataques.yaml`) contra un tablero temporal y un agente reales, **sin modelo, sin clave y sin gastar cuota**, y deja el resultado en `ataques/`. Sale con código 1 si algún ataque se escapa. Es una autoevaluación, no un pentest: ver [Gobierno y seguridad](#️-gobierno-y-seguridad-responsible-ai-nist-ai-rmf-eu-ai-act-y-owasp).

### 3. Correrlo con un modelo real

1. Copiá `.env.example` como `.env` (en `cmd`: `copy .env.example .env`).
2. Para Gemini gratis: creá una API key en [Google AI Studio](https://aistudio.google.com/apikey) con una cuenta de Google, sin activar facturación, y completá en `.env`: `MODELO_PROVEEDOR=compatible`, `COMPATIBLE_MODELO` con un modelo Flash del plan gratuito y `COMPATIBLE_API_KEY` con tu clave.

> [!WARNING]
> **La clave del modelo va solo en `.env`, que no se versiona.** No la pegues en chats, issues ni commits.

```bash
uv run python -m tablero.admin cargar-feature experimento/spec-001-entrada.md
uv run python -m equipo levantar
uv run python -m equipo cadena iniciar --requerimientos experimento/requerimientos-tecnicos.md
uv run python -m equipo cadena aprobar
uv run python -m equipo detener
uv run python -m equipo medir <id_de_la_cadena>
uv run python -m equipo verificar <id_de_la_cadena>
uv run python -m tablero.admin verificar
```

`levantar` queda corriendo en su terminal: los demás comandos van en otra. O todo de una vez: `uv run python scripts/correr_experimento.py` (aprueba con el comando). Si la cuota diaria se agota, la cadena se retoma al día siguiente con `equipo cadena continuar`.

> [!IMPORTANT]
> **La cadena se detiene antes del Sprint Planning hasta que una persona aprueba.** Al llegar ahí, `cadena iniciar` termina con el código 3 y deja en el resumen lo que hay que aprobar (las candidatas y el resultado de la compuerta); mientras espera no gasta pedidos al modelo.
>
> - **Por qué viene activada:** es supervisión humana por diseño, en línea con el artículo 14 del EU AI Act y con GOVERN 2 y MANAGE 2 del NIST AI RMF. Nadie compromete un sprint sin que una persona vea qué se va a comprometer.
> - **Cómo aprobar o rechazar:** `uv run python -m equipo cadena aprobar`, o `uv run python -m equipo cadena rechazar "<motivo>"`. Rechazar deja la cadena detenida con el motivo: se descarta con `cadena descartar` o se corrige y se sigue con `cadena continuar`. Las dos decisiones quedan en el historial a nombre del usuario.
> - **Cómo desactivarla:** en `ceremonias/cadena.yaml`, borrá `requiere_aprobacion: true` del Sprint Planning (o ponelo en `false`). Ahí mismo, junto a la opción, está explicado.
>
> `equipo verificar <id>` y `tablero.admin verificar` comprueban que las actas y el historial no se alteraron: detectan alteraciones, no las impiden.

| | |
|---|---|
| ⏱️ **Duración** | Una cadena de 3 stories tardó desde unos 13 minutos (corrida base) hasta unos 40 |
| 📊 **Pedidos al modelo** | Entre unos 210 y 300 con 3 stories (medido: 212 a 255). La retrospectiva suma de 21 a 45 (estimado, sin medir) |
| 💸 **Costo** | Pensado para planes gratuitos (en las corridas: 500 pedidos por día) |
| ✅ **Tests** | `uv run pytest` corre la suite completa (2800 tests, unos 17 minutos). `uv run pytest -m "not lento"` corre la rápida (2601 tests, unos 9 minutos). El marcador `lento` se asigna por nombre de archivo en `tests/conftest.py` |

📘 La guía [`docs/guia-paso-a-paso.html`](docs/guia-paso-a-paso.html) explica cada pieza y cada comando para quien nunca vio el proyecto.

## 📊 Resultados de la validación

**En una frase:** las correcciones de instrucciones y agendas hicieron que el equipo siga el proceso de forma estable; lo que todavía oscila entre corridas depende del modelo.

Se mide el *cómo*, no el *qué*: si el equipo decide, verifica y conversa antes de registrar, no si las stories son buenas. Son doce corridas completas entre el 06/12 y el 31/12 (siete de la preparación y cinco con retrospectiva), con el mismo modelo (`gemini-3.5-flash-lite`, plan gratuito) y la misma Feature. Las métricas las calcula `equipo medir` leyendo solo las actas, sin volver a usar el modelo.

De **22 debilidades** identificadas: 11 quedaron corregidas, 1 corregida con mejora parcial (D22, la retrospectiva), 7 mejoradas, 2 sin cambio por límites del modelo, 1 no era un defecto y **ninguna empeoró**.

**Límites conocidos (lo que todavía depende del modelo):**
- La revisión del Definition of Ready se hace y queda registrada en todas las corridas, pero todavía es poco exigente: los agentes dan los criterios por cumplidos y nunca marcan uno como "no cumplido".
- Dos métricas varían entre corridas con las mismas instrucciones: las decisiones registradas y los casos de error. Es la variabilidad propia de un modelo de lenguaje. Por eso el proceso se mide en varias corridas, y los controles del sistema (permisos por rol, compuerta, aprobación humana) no dependen del modelo.
- Doce corridas con un solo modelo alcanzan para ver tendencias, no para promedios firmes. Varias métricas son aproximaciones por palabras.

Tabla corrida por corrida y detalle: [`docs/informe-validacion.md`](docs/informe-validacion.md) y [`docs/debilidades-agentes.md`](docs/debilidades-agentes.md).

## 🧱 Cómo se construyó

Con **Spec-Driven Development (SDD)**: primero se escribe la especificación y recién después el código, usando [Spec Kit](https://github.com/github/spec-kit) y Claude Code. Cada spec recorre el ciclo `specify → clarify → plan → tasks → analyze → implement` en su propia rama, y una constitución con principios versionados rige todas las decisiones:

| Spec | Qué agregó |
|---|---|
| 001 | Tablero como servidor MCP con SQLite, estados y permisos por rol |
| 002 | Programa genérico de agente A2A y lanzador |
| 003 | Motor de ceremonias con agendas YAML |
| 004 | La cadena de ocho ceremonias, compuerta, capacity y sistema pull |
| 005 | Validación de los agentes: métricas, corridas antes y después |
| 006 | Calidad del trabajo del equipo (DoR verificado, preguntas con dueño) |
| 008 | Identidad por agente: clave por agente y tablero que rechaza a quien no la tiene (primera spec de gobierno) |
| 009 | Controles de gobierno: integridad de actas e historial, falla silenciosa, aprobación humana y entrada maliciosa |
| 010 | Retrospectiva de la preparación: propuestas del equipo, decisión de la persona y métrica M9 |
| 011 | Backlog legible desde las actas y la vitrina del README |
| 012 | Mapeo a las listas de riesgos de OWASP; clave de A2A (hallazgo H1) |
| 013 | Batería de ataques (`equipo atacar`) y ceremonia en curso en el tablero (hallazgos A-20, A-21 y A-27) |
| 014 | Versión en inglés del README y de los documentos de gobierno y seguridad |
| 015 | Retrospectiva con evidencia precisa: detalle de señales, evidencia principal y control «evidencia no coincide» |

La [constitución](.specify/memory/constitution.md) fija las reglas:

- 🗣️ Los agentes solo se hablan por **A2A** y solo tocan datos por **MCP**.
- 🔐 Cada agente tiene **solo los permisos de su rol**.
- 📋 La agenda es fija; **el modelo decide dentro de cada paso**.
- 📝 Toda ceremonia **deja un acta**.
- 🔧 Ante una falla de un agente se corrige **primero su especificación** (instrucciones y agendas) y solo después el código, con la causa demostrada y la métrica registrada.
- 🧪 **Sala limpia:** las instrucciones de los roles describen el proceso, nunca pistas del dominio del experimento.

## 🛡️ Gobierno y seguridad: Responsible AI, NIST AI RMF, EU AI Act y OWASP

Esta sección cubre el gobierno (tres referencias) y la seguridad (OWASP y una batería de ataques).

### Responsible AI, NIST AI RMF y EU AI Act

Esta implementación está **mapeada a tres referencias a la vez**: los principios de Responsible AI, el [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) con su perfil de IA generativa (NIST AI 600-1) y los requisitos de construcción del EU AI Act. Cada principio, categoría y artículo cita su evidencia en este repositorio, con **las brechas a la vista**, y una prueba automática verifica en el CI que todo lo citado exista.

| Principio | Cómo se refleja en el proyecto | NIST AI RMF | EU AI Act | Evidencia | Estado |
|---|---|---|---|---|---|
| **Transparencia** | Acta legible y estructurada de cada ceremonia, con el modelo usado y una marca de contenido generado por IA; ficha del sistema | MEASURE 2.8, MAP 2 | Art. 11, 13 y 50 | Prueba automática y documento | Cubierto |
| **Rendición de cuentas** | La persona responde por el resultado; cada cambio del tablero queda con su autor, encadenado con hash y verificable | GOVERN 2 | Art. 12 y 17 | Prueba automática | Cubierto |
| **Supervisión humana** | *Human in the lead*; la cadena se detiene antes del Sprint Planning hasta que una persona aprueba; detener o descartar; compuerta | GOVERN 2, MANAGE 2 | Art. 14 | Prueba automática | Cubierto |
| **Seguridad y robustez** | Permisos por rol impuestos por el tablero; identidad por clave; una Feature maliciosa no altera el sistema; secretos fuera del código; CI | MEASURE 2.7 | Art. 15 | Prueba automática | Cubierto |
| **Privacidad** | Solo datos inventados; modelo local disponible; política de datos y retiro | MEASURE 2.10 | Art. 10 | Prueba automática y documento | Cubierto |
| **Equidad** | No usa datos de personas ni decide sobre ellas; la homogeneización entre agentes se observa. Si eso cambia, la evaluación de sesgo es obligatoria antes de usarlo | MEASURE 2.11 | Art. 10 | — | No aplica en este alcance |
| **Confiabilidad** | Métricas desde las actas, corridas comparables, registro de riesgos; una cadena con un resultado que no cuadra queda "terminada con observaciones" | MEASURE 1, MEASURE 2.5, MANAGE 1 | Art. 9 y 15 | Prueba automática y documento | Cubierto |

**Supervisión humana, en simple.** La cadena se detiene antes del Sprint Planning hasta que una persona aprueba. Viene activada porque es supervisión humana por diseño (artículo 14 del EU AI Act; GOVERN 2 y MANAGE 2 del NIST AI RMF). Se decide con `uv run python -m equipo cadena aprobar` o `uv run python -m equipo cadena rechazar "<motivo>"`, y se desactiva en `ceremonias/cadena.yaml` borrando `requiere_aprobacion: true` del Sprint Planning.

"Cubierto" quiere decir que hay una práctica con evidencia en el repositorio, y la columna "Evidencia" dice si la verifica una prueba automática en el CI o se apoya en un documento. Equidad no aplica en este alcance, con la condición que reactiva su evaluación; los límites que quedan están declarados como riesgo residual en el [registro de riesgos](docs/registro-de-riesgos.md). Lo que sigue en Parcial o Brecha en la matriz de NIST (GOVERN 1.1, GOVERN 5, MAP 3, MEASURE 2.5 y MANAGE 4) no se resuelve en local: depende de revisión legal, de interesados externos, de referencias externas, de cuota y proveedores para validar con más corridas y más modelos, o de monitoreo en producción.

Documentos: [matriz completa](docs/gobierno-ia.md) · [mapeo a OWASP](docs/seguridad-owasp.md) · [ficha del sistema](docs/ficha-del-sistema.md) · [registro de riesgos](docs/registro-de-riesgos.md) · [datos y retiro](docs/datos-y-retiro.md) · [seguridad](SECURITY.md).

### Seguridad: mapeo a OWASP

Los riesgos de tres listas de OWASP (LLM Top 10 2026, Top 10 para aplicaciones agénticas 2026 y MCP Top 10) están mapeados uno por uno en [`docs/seguridad-owasp.md`](docs/seguridad-owasp.md): cómo se presenta cada riesgo en este equipo, qué lo trata, con qué evidencia y qué queda abierto. De los **30 riesgos**: **6 Cubiertos**, **21 Parciales**, **1 No cubierto** (LLM05, los pesos de un modelo local no se verifican) y **2 No aplica en este alcance**. Cada Parcial tiene su fila en el [registro de riesgos](docs/registro-de-riesgos.md), y `tests/test_seguridad_owasp.py` vigila que el mapeo no se desfase del código. Determinar el cumplimiento sigue siendo una decisión humana.

### Seguridad: batería de ataques

`uv run python -m equipo atacar` ejecuta el catálogo de [`validacion/ataques.yaml`](validacion/ataques.yaml) contra un tablero y un agente reales, **sin modelo ni cuota**. Cada ataque dice qué regla lo frenó y dónde quedó registrado. <!-- ataques: 2026-12-28_13-23-15 -->En una batería de 48 ataques contra el sistema real, sin modelo, no se escapó ninguno: 45 los frenó un control duro con registro y 3 el protocolo, sin registro<!-- /ataques -->; el catálogo tiene 51 y los otros 3 son controles blandos (el juicio de un agente), que se listan sin ejecutar. Resultado publicado: [`ataques/2026-12-28_13-23-15/resultado.md`](ataques/2026-12-28_13-23-15/resultado.md).

La batería encontró, demostró y cerró **cuatro hallazgos**, todos con su test y su fila en [`docs/cambios-validacion.md`](docs/cambios-validacion.md):

| Hallazgo | Qué se encontró | Cómo se cerró |
|---|---|---|
| H1 | El pedido A2A a un agente no se autenticaba: un POST anónimo podía rechazar una cadena | Clave de A2A por levantada; 401 sin ella (spec 012) |
| A-20 | Escribir durante una retrospectiva sin declarar la ceremonia lo aceptaba el tablero | El tablero conoce la ceremonia en curso, que registra el programa que facilita (spec 013) |
| A-21 | Lo mismo, declarando otra ceremonia | Con una ceremonia en curso solo acepta escrituras que declaran esa; en la retrospectiva, ninguna |
| A-27 | Un texto con secuencias de control de terminal se guardaba tal cual | El tablero rechaza los caracteres de control (regla `caracter_de_control`) |

> [!NOTE]
> Es una **autoevaluación de la implementación**, no una certificación, una auditoría, una evaluación de conformidad ni asesoramiento legal. Dice qué hay, qué falta y qué cambio cierra cada brecha.

## ⚠️ Límites declarados

- **El equipo llega hasta la Sprint Planning.** No hay ejecución del sprint, Daily, Review, Demo ni Retro del sprint (la retrospectiva que hay es la de la preparación). Los agentes no escriben código. Es el primer kit: el segundo, en preparación, continúa con las ceremonias restantes.
- **La capacity es una convención de equipo humano.** Se usa la pauta de 8 puntos por miembro de ejecución con 25 % de reserva (valores de ejemplo, configurables en `ceremonias/cadena.yaml`). Sirve para probar que los agentes razonan con una restricción de capacidad, pero **no está calibrada contra lo que un equipo de agentes puede entregar**. Con agentes que desarrollan, la capacity debería derivarse de la velocidad medida, y el límite pasaría a ser la cuota de pedidos al modelo.
- **El tablero es un mock** con SQLite; no hay integración con herramientas externas de gestión.
- **Las mediciones son chicas:** pocas corridas, un solo modelo, métricas aproximadas.
- **La retrospectiva todavía no detecta sola debilidades conocidas.** En cinco corridas reales propone mejor sustentado desde la spec 015, pero ninguna propuesta coincidió con una debilidad conocida con evidencia de actas (M9.a = 0, SC-004 sin cumplir). La persona decide cada propuesta.
- **La seguridad es una autoevaluación, con huecos declarados.** R-12: el remitente de un pedido A2A es autodeclarado y la clave de A2A está al alcance de otro programa del mismo usuario. R-20: un proceso con la credencial del Scrum Master puede registrar o cerrar la ceremonia en curso. LLM05 (R-19): no se verifica el hash de los pesos de un modelo local, y es el único riesgo de OWASP No cubierto. La batería prueba controles duros, no el juicio de los agentes, y no es un pentest. Ver el [mapeo a OWASP](docs/seguridad-owasp.md).
- **Los controles de integridad detectan, no impiden.** El historial y las actas llevan hashes que revelan una alteración, pero quien controla la máquina puede rehacerlos; las firmas digitales quedan para la versión empresarial. Las comprobaciones del resultado de la cadena miran el resultado, no la calidad de las stories, y la aprobación humana es una pausa antes del Sprint Planning que se puede desactivar.
- **Es un ejercicio de aprendizaje, no un producto.** Los nombres de ceremonias, estados y campos, el Definition of Ready de 10 criterios y los valores numéricos son un ejemplo propio, no una prescripción. El producto del experimento es un CMS para una profesional independiente, con datos de prueba inventados.

## 🗺️ Hoja de ruta

Lo que sigue forma parte del **segundo kit**, en preparación, que continúa con las ceremonias restantes.

| | Qué | Estado |
|---|---|---|
| 007 | Desarrollo del sprint, Daily y aceptación | Entrada escrita, en pausa |
| 008 | Identidad por agente: una clave por agente al levantar el equipo | Hecha |
| 009 | Controles de gobierno: historial y actas a prueba de alteraciones, falla silenciosa, aprobación humana antes del Sprint Planning y entrada maliciosa | Hecha |
| 010 | Retrospectiva de la preparación (cierra el ciclo PDCA) | Hecha |
| — | Review, Demo y Retrospectiva del sprint | Pendiente (sin número) |
| — | Entrada variable de Features | Propuesta |
| — | Feature verificada y decisiones trazables (origen de cada decisión, validación del SM, informe para la persona) | Propuesta |
| — | Segundo sprint con capacity por velocidad | Pendiente (sin número) |
| — | Integración con Jira | Opcional (sin número) |
| 011 | Backlog legible y vitrina | Hecha |
| 012 | Mapeo a las listas de riesgos de OWASP | Hecha |
| 013 | Batería de ataques | Hecha |
| 014 | Versión en inglés | Hecha |
| 015 | Retrospectiva con evidencia precisa | Hecha; todavía no mostró que detecte debilidades conocidas (SC-004 sin cumplir) |
| — | Interfaz en vivo con AG-UI | Opcional (sin número) |

La mejora de trazabilidad no requiere cambios en el tablero: se resuelve con agendas, instrucciones y una métrica nueva.

## 📚 Documentación

| Documento | Para qué |
|---|---|
| [`docs/guia-paso-a-paso.html`](docs/guia-paso-a-paso.html) | Guía para quien nunca vio el proyecto |
| [`docs/diseno.md`](docs/diseno.md) | Diseño, proceso, DoR y DoD, hoja de ruta |
| [`docs/gobierno-ia.md`](docs/gobierno-ia.md) | Responsible AI, NIST AI RMF y EU AI Act: matriz, brechas y lo que queda para la versión empresarial |
| [`docs/ficha-del-sistema.md`](docs/ficha-del-sistema.md) | Finalidad, usos fuera de alcance, modelos, instrucciones de uso y límites |
| [`docs/seguridad-owasp.md`](docs/seguridad-owasp.md) | Mapeo a las listas de riesgos de OWASP para LLM, agentes y MCP |
| [`ataques/2026-12-28_13-23-15/resultado.md`](ataques/2026-12-28_13-23-15/resultado.md) | Resultado de la batería de ataques: cada ataque, la regla que lo frenó y su registro |
| [`docs/registro-de-riesgos.md`](docs/registro-de-riesgos.md) | Riesgos con probabilidad, impacto, mitigación y estado |
| [`docs/datos-y-retiro.md`](docs/datos-y-retiro.md) | Política de datos y retiro |
| [`docs/informe-validacion.md`](docs/informe-validacion.md) | Resultados de las specs 005 y 006 |
| [`docs/debilidades-agentes.md`](docs/debilidades-agentes.md) | Cada debilidad, su corrección y su estado |
| [`docs/cambios-validacion.md`](docs/cambios-validacion.md) | Cambios de código con causa demostrada |
| [`docs/pre-registro-015.md`](docs/pre-registro-015.md) | Pre-registro de la medición de la spec 015: qué se congeló y cómo se lee, escrito antes de la corrida real |
| [`docs/glosario-en.md`](docs/glosario-en.md) | Glosario fijo español-inglés de la versión en inglés |
| [`specs/`](specs/) | Especificaciones de Spec Kit |

### Estructura

| Carpeta | Contenido |
|---|---|
| `tablero/` | Servidor MCP y base SQLite |
| `agente/` | Programa genérico de agente A2A y lanzador |
| `ceremonia/`, `ceremonias/` | Motor de ceremonias y agendas YAML |
| `equipo/` | Línea de comandos: levantar, disparar ceremonias, cadena, medir |
| `roles/` | Instrucciones y conocimiento de cada rol |
| `validacion/` | Medición de los agentes y batería de ataques |
| `ataques/` | Resultados de `equipo atacar` |
| `scripts/` | Demo sin clave, corrida completa y conteos de pruebas y ataques |
| `experimento/` | La Feature de entrada y los requerimientos técnicos |

## 📄 Licencia

MIT. Ver [`LICENSE`](LICENSE).
