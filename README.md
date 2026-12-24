<div align="center">

# 🤖 Scrum agéntico

**Un equipo Scrum de seis agentes de IA independientes que prepara un sprint de punta a punta.**
Conversan por A2A, trabajan sobre un tablero MCP y dejan un acta de cada ceremonia.

![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![A2A](https://img.shields.io/badge/protocolo-A2A-6f42c1)
![MCP](https://img.shields.io/badge/tablero-MCP%20%2B%20SQLite-0b7285)
![Spec Kit](https://img.shields.io/badge/construido%20con-Spec%20Kit-24292f)
![CI](https://github.com/contesl/agentic-scrum-team/actions/workflows/ci.yml/badge.svg)
![Tests](https://img.shields.io/badge/tests-2000%2B-2da44e)
![Licencia](https://img.shields.io/badge/licencia-MIT-blue)

[Qué es](#-qué-es) · [Cómo fluye](#-cómo-fluye) · [Arquitectura](#-arquitectura) · [Inicio rápido](#-inicio-rápido) · [Resultados](#-resultados-de-la-validación) · [Gobierno de IA](#️-gobierno-de-ia-nist-ai-rmf-y-eu-ai-act) · [Límites](#-límites-declarados) · [Hoja de ruta](#-hoja-de-ruta)

</div>

> **In English:** a team of six independent AI agents (Scrum Master, Product Owner, Tech Architect, Quality Engineer and two developers with different personalities) that run Scrum ceremonies end to end, from a single input Feature to a committed sprint. Agents talk to each other over **A2A**, use a shared **MCP** board (SQLite) with role-based permissions, and leave written minutes of every ceremony. The repo also contains a measurement harness (`equipo medir`) used to validate and harden the agents' *process* (not their output) with before/after runs. It is a learning project built with Spec-Driven Development (SDD), using Spec Kit and Claude Code; most documentation is in Spanish. It is mapped to the NIST AI RMF 1.0 (self-assessment with its gaps in plain sight; the EU AI Act is used as a design reference). It covers the first kit, up to Sprint Planning; a second kit, covering the remaining ceremonies, is in preparation.

---

## 🎯 Qué es

Un proyecto de aprendizaje sobre IA generativa: ¿puede un equipo de agentes **independientes** hacer el trabajo de preparación de un sprint, y cómo se mide si lo hace bien?

- **Seis agentes, seis procesos.** Cada rol es un agente distinto, con su identidad, instrucciones, conocimiento y permisos.
- **Ceremonias como datos.** Cada ceremonia es una agenda en YAML que sigue un motor genérico. El Scrum Master la facilita y los agentes deciden qué decir dentro de cada paso.
- **Todo deja huella.** Cada ceremonia y cada cadena producen un acta legible (`.md`) y estructurada (`.json`).
- **Se mide el *cómo*, no el *qué*.** `equipo medir` calcula métricas leyendo solo las actas, para comparar corridas antes y después de cada corrección.

> [!IMPORTANT]
> **Alcance honesto.** El equipo llega hasta el comienzo del desarrollo: parte de una Feature y termina con un sprint planificado (con goal y capacity) y sus stories comprometidas. **No ejecuta el sprint** (no hay Daily, desarrollo, pruebas ni Review) y los agentes **no programan** el producto. Este repositorio es el **primer kit**: estamos preparando un **segundo kit** que continúa con las ceremonias restantes (Daily, desarrollo del sprint, Review y Retrospectiva). Ver [Límites declarados](#-límites-declarados).

## 🔄 Cómo fluye

Entra una **Feature** y salen **stories comprometidas en un sprint**, pasando por ocho ceremonias en cadena, sin intervención:

```mermaid
flowchart LR
    F([Feature + requerimientos técnicos]) --> A[Fundamentos técnicos]
    A --> B[Story Writing #1]
    B --> C[Prioritization #1]
    C --> D[Backlog Refinement #1]
    D --> E[Story Writing #2]
    E --> G[Prioritization #2]
    G --> H[Backlog Refinement #2]
    H --> I{{Compuerta del SM<br/>más del 90 % Ready}}
    I --> J[Sprint Planning<br/>sistema pull]
    J --> K([Sprint con goal<br/>stories en Committed])
```

| Ceremonia | Entrada | Salida |
|---|---|---|
| Fundamentos | Feature y requerimientos técnicos | Decisiones de base y preguntas con dueño |
| Story Writing | Feature y fundamentos | Stories en `Draft` |
| Prioritization | Stories en `Draft` | Stories en `Prioritized` (o `Dropped`) |
| Backlog Refinement | Stories en `Prioritized` | Stories en `Ready`: Definition of Ready, criterios y estimación por planning poker |
| Sprint Planning | Stories `Ready`, capacity y prioridad | Sprint con goal y stories en `Committed` |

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
    ACTAS --> M[equipo medir<br/>métricas M1 a M8]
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

La persona marca la dirección y es responsable del resultado; los agentes son autónomos dentro de las ceremonias, incluido el PO, y no hay aprobaciones humanas intermedias.

| La persona | Los agentes |
|---|---|
| Escribe la **Feature** y los requerimientos técnicos | Deciden dentro de cada ceremonia |
| Decide cuándo correr y gestiona la cuota | Registran en el tablero lo que no está en la Feature como pregunta o riesgo |
| Lee actas y métricas | Dejan un acta de cada ceremonia |
| Corrige instrucciones y agendas | |

La Feature es la **única entrada que llega de afuera**, y su calidad condiciona todo lo que sigue.

## 🚀 Inicio rápido

**Plataforma: Windows.** Es donde se desarrolló y donde se prueba: en cada cambio, GitHub Actions instala el proyecto desde cero en una máquina Windows limpia, revisa el estilo, corre las pruebas rápidas y la demo de abajo. Otros sistemas no están probados.

**Requisitos:** Python 3.13+ y [uv](https://docs.astral.sh/uv/). Los puertos 8000 a 8006 y 8100 tienen que estar libres.

**Costo cero.** Todo lo que hay acá está pensado para no gastar nada: la demo no usa ningún modelo real, Ollama corre en tu máquina y Gemini tiene un plan gratuito (no hace falta activar facturación). El proyecto no depende de un proveedor: el modelo se elige en `.env` entre un modelo falso para pruebas, Ollama, cualquier servicio con API compatible con OpenAI (por defecto Gemini) o Claude, que sí tiene costo. Si usás un proveedor pago, el costo corre por tu cuenta.

### 1. Ver el equipo andar, sin clave

```bash
uv sync
uv run python scripts/demo_sin_clave.py
```

Tarda un par de minutos. Corre los seis agentes con un modelo falso que contesta con respuestas escritas de antemano, en una carpeta temporal: no toca tu `.env` ni tus datos. Muestra la cadena completa, incluido un corte como si se agotara la cuota diaria y su continuación, y termina con el resumen del sprint armado. Los textos son de prueba: sirve para ver el proceso, no la calidad de un modelo.

### 2. Correrlo con un modelo real

1. Copiá `.env.example` como `.env` (en `cmd`: `copy .env.example .env`).
2. Para Gemini gratis: creá una API key en [Google AI Studio](https://aistudio.google.com/apikey) con una cuenta de Google, sin activar facturación, y completá en `.env`: `MODELO_PROVEEDOR=compatible`, `COMPATIBLE_MODELO` con un modelo Flash del plan gratuito y `COMPATIBLE_API_KEY` con tu clave.

> [!WARNING]
> **La clave del modelo va solo en `.env`, que no se versiona.** No la pegues en chats, issues ni commits.

```bash
uv run python -m tablero.admin cargar-feature experimento/spec-001-entrada.md
uv run python -m equipo levantar
uv run python -m equipo cadena iniciar --requerimientos experimento/requerimientos-tecnicos.md
uv run python -m equipo detener
uv run python -m equipo medir <id_de_la_cadena>
```

`levantar` queda corriendo en su terminal: los demás comandos van en otra. O todo de una vez: `uv run python scripts/correr_experimento.py`. Si la cuota diaria se agota, la cadena se retoma al día siguiente con `equipo cadena continuar`.

| | |
|---|---|
| ⏱️ **Duración** | Una cadena de 3 stories tardó desde unos 13 minutos (corrida base) hasta unos 40 |
| 📊 **Pedidos al modelo** | Entre unos 210 y 300 con 3 stories (medido: 212 a 255) |
| 💸 **Costo** | Pensado para planes gratuitos (en las corridas: 500 pedidos por día) |
| ✅ **Tests** | `uv run pytest` corre la suite completa (2056 tests, unos 13 minutos). `uv run pytest -m "not lento"` corre la rápida (1890 tests, unos 6 minutos). El marcador `lento` se asigna por nombre de archivo en `tests/conftest.py` |

📘 La guía [`docs/guia-paso-a-paso.html`](docs/guia-paso-a-paso.html) explica cada pieza y cada comando para quien nunca vio el proyecto.

## 📊 Resultados de la validación

Se midió el *cómo* trabajan los agentes, con el mismo modelo (`gemini-3.5-flash-lite`, plan gratuito) y la misma entrada, en una corrida base y varias con las correcciones (specs 005 y 006). Las métricas se calculan leyendo solo las actas.

| Métrica | Base | 005 (a) | 005 (b) | 006 (09/12) | 006 (10/12) |
|---|---|---|---|---|---|
| **M1** Decisiones registradas en el tablero | 0,00 | 1,00 | 1,00 | 0,00 | 1,00 |
| **M2** Criterios con caso de error o límite | 0,33 | 1,00 | 1,00 | 1,00 | 0,67 |
| **M3b.a** DoR verificado en el tablero antes de registrarse | 0,23 | 0,70 | 0,70 | 1,00 | 1,00 |
| **M3b.b** Criterios de equipo hablados antes de registrarse | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 |
| **M5** Contexto recortado | 6 | 0 | 0 | 0 | — |
| **M6** Segunda ronda del planning poker | 0,00 | 1,00 | 1,00 | n/a | 1,00 |
| **M8** Preguntas del PO sin decidir | 2 | 3 | — | 0 | 0 |

De **21 debilidades** identificadas: 11 quedaron corregidas, 7 mejoradas, 2 sin cambio por límites del modelo, 1 no era un defecto y **ninguna empeoró**.

**Lo que no mejoró, dicho con claridad:**
- La revisión del Definition of Ready sigue siendo formularia: en las corridas medidas, los 30 criterios salieron "cumplidos" y ninguno "no cumplido".
- M1 oscila entre 0,00 y 1,00 con las mismas agendas: es variación del modelo, no un efecto de las correcciones.
- Hay una corrida base y una sola corrida por versión nueva, así que parte de cada diferencia puede ser variación del modelo. Varias métricas son aproximaciones por palabras.

Detalle completo: [`docs/informe-validacion.md`](docs/informe-validacion.md) y [`docs/debilidades-agentes.md`](docs/debilidades-agentes.md).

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

La [constitución](.specify/memory/constitution.md) fija las reglas:

- 🗣️ Los agentes solo se hablan por **A2A** y solo tocan datos por **MCP**.
- 🔐 Cada agente tiene **solo los permisos de su rol**.
- 📋 La agenda es fija; **el modelo decide dentro de cada paso**.
- 📝 Toda ceremonia **deja un acta**.
- 🔧 Ante una falla de un agente se corrige **primero su especificación** (instrucciones y agendas) y solo después el código, con la causa demostrada y la métrica registrada.
- 🧪 **Sala limpia:** las instrucciones de los roles describen el proceso, nunca pistas del dominio del experimento.

## 🛡️ Gobierno de IA: NIST AI RMF y EU AI Act

El proyecto está **mapeado, categoría por categoría, al [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1)**, con la evidencia de cada práctica en este repositorio y **las brechas a la vista**. Una prueba automática verifica que todo lo que el mapeo cita exista.

| Función NIST | Cómo se refleja en el proyecto |
|---|---|
| **Govern** | Constitución con principios versionados, permisos por rol impuestos por el servidor, esquema *human in the lead* |
| **Map** | Alcance y límites declarados, categorización del sistema, debilidades clasificadas por causa |
| **Measure** | Ocho métricas calculadas solo desde las actas, corridas comparables antes y después |
| **Manage** | Corregir primero la especificación del agente, registrar cada cambio con su causa, detener o descartar una cadena |

El **EU AI Act** se toma como referencia de diseño (trazabilidad, supervisión humana, gestión de riesgos), con las fechas vigentes tras el Digital Omnibus.

> [!NOTE]
> Es una **autoevaluación**, no una certificación, una auditoría ni asesoramiento legal. Dice qué hay, qué falta y qué se haría para un uso empresarial: ver [`docs/gobierno-ia.md`](docs/gobierno-ia.md).

## ⚠️ Límites declarados

- **El equipo llega hasta la Sprint Planning.** No hay ejecución del sprint, Daily, Review, Demo ni Retro. Los agentes no escriben código. Es el primer kit: el segundo, en preparación, continúa con las ceremonias restantes.
- **La capacity es una convención de equipo humano.** Se usa la pauta de 8 puntos por miembro de ejecución con 25 % de reserva (valores de ejemplo, configurables en `ceremonias/cadena.yaml`). Sirve para probar que los agentes razonan con una restricción de capacidad, pero **no está calibrada contra lo que un equipo de agentes puede entregar**. Con agentes que desarrollan, la capacity debería derivarse de la velocidad medida, y el límite pasaría a ser la cuota de pedidos al modelo.
- **El tablero es un mock** con SQLite; no hay integración con herramientas externas de gestión.
- **Las mediciones son chicas:** pocas corridas, un solo modelo, métricas aproximadas.
- **Es un ejercicio de aprendizaje, no un producto.** Los nombres de ceremonias, estados y campos, el Definition of Ready de 10 criterios y los valores numéricos son un ejemplo propio, no una prescripción. El producto del experimento es un CMS para una profesional independiente, con datos de prueba inventados.

## 🗺️ Hoja de ruta

Lo que sigue forma parte del **segundo kit**, en preparación, que continúa con las ceremonias restantes.

| | Qué | Estado |
|---|---|---|
| 007 | Desarrollo del sprint, Daily y aceptación | Entrada escrita, en pausa |
| 008 | Review, Demo y Retrospectiva | Pendiente |
| — | Entrada variable de Features | Propuesta |
| — | Feature verificada y decisiones trazables (origen de cada decisión, validación del SM, informe para la persona) | Propuesta |
| 009 | Segundo sprint con capacity por velocidad | Pendiente |
| 010 | Integración con Jira | Opcional |
| 011 | Interfaz en vivo con AG-UI | Opcional |

La mejora de trazabilidad no requiere cambios en el tablero: se resuelve con agendas, instrucciones y una métrica nueva.

## 📚 Documentación

| Documento | Para qué |
|---|---|
| [`docs/guia-paso-a-paso.html`](docs/guia-paso-a-paso.html) | Guía para quien nunca vio el proyecto |
| [`docs/diseno.md`](docs/diseno.md) | Diseño, proceso, DoR y DoD, hoja de ruta |
| [`docs/gobierno-ia.md`](docs/gobierno-ia.md) | Mapeo a NIST AI RMF, brechas y consideraciones del EU AI Act |
| [`docs/informe-validacion.md`](docs/informe-validacion.md) | Resultados de las specs 005 y 006 |
| [`docs/debilidades-agentes.md`](docs/debilidades-agentes.md) | Cada debilidad, su corrección y su estado |
| [`docs/cambios-validacion.md`](docs/cambios-validacion.md) | Cambios de código con causa demostrada |
| [`specs/`](specs/) | Especificaciones de Spec Kit |

### Estructura

| Carpeta | Contenido |
|---|---|
| `tablero/` | Servidor MCP y base SQLite |
| `agente/` | Programa genérico de agente A2A y lanzador |
| `ceremonia/`, `ceremonias/` | Motor de ceremonias y agendas YAML |
| `equipo/` | Línea de comandos: levantar, disparar ceremonias, cadena, medir |
| `roles/` | Instrucciones y conocimiento de cada rol |
| `validacion/` | Medición de los agentes |
| `experimento/` | La Feature de entrada y los requerimientos técnicos |

## 📄 Licencia

MIT. Ver [`LICENSE`](LICENSE).
