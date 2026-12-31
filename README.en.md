[Español](README.md) · [English](README.en.md)

<div align="center">

# 🤖 Agentic Scrum

**A Scrum team of six independent AI agents that prepares a sprint end to end.**
They talk over A2A, work on an MCP board and leave minutes of every ceremony.

</div>

**Governance by design for AI agents.** The controls that matter do not depend on the model: the board enforces each role's permissions, each agent proves its identity with a key, a person approves before the team commits the sprint and decides on the improvements the team proposes, the history detects whether someone altered it, and a Feature with malicious instructions does not change the system even if a model obeys them. Those controls are mapped to Responsible AI, the NIST AI RMF, the EU AI Act and the OWASP risk lists for LLMs and agents, with automated tests in CI and the gaps in plain view. It is a self-assessment, not a certification: see the [governance matrix](docs/gobierno-ia.en.md) and the [OWASP mapping](docs/seguridad-owasp.en.md). <!-- ataques: 2026-12-28_13-23-15 -->In a battery of 48 attacks against the real system, with no model, none got through: a hard control with a record blocked 45, and the protocol blocked 3 without a record<!-- /ataques -->. Determining compliance is a human decision, for whoever audits: this mapping informs it, it does not make it.

<div align="center">

![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![A2A](https://img.shields.io/badge/protocol-A2A-6f42c1)
![MCP](https://img.shields.io/badge/board-MCP%20%2B%20SQLite-0b7285)
![Spec Kit](https://img.shields.io/badge/built%20with-Spec%20Kit-24292f)
![CI](https://github.com/contesl/agentic-scrum-team/actions/workflows/ci.yml/badge.svg)
![Tests](https://img.shields.io/badge/tests-2000%2B-2da44e)
![License](https://img.shields.io/badge/license-MIT-blue)

[Showcase](#-showcase) · [What it is](#-what-it-is) · [Test case](#-the-test-case-what-goes-in-and-what-comes-out) · [How it flows](#-how-it-flows) · [Architecture](#-architecture) · [Quick start](#-quick-start) · [Results](#-validation-results) · [Governance and security](#️-governance-and-security-responsible-ai-nist-ai-rmf-eu-ai-act-and-owasp) · [Limits](#-declared-limits) · [Roadmap](#-roadmap)

</div>

## 🔍 Showcase

What is worth opening first. The examples come from a real run: the chain `2026-12-29_12-33-11_cadena`, which goes from the foundations to Sprint Planning and ends with the retrospective.

> [!NOTE]
> **About the evidence being in Spanish.** The minutes, the backlogs and the results in `ataques/` are evidence produced by the system, and they are in Spanish; so are the role instructions, the agendas and the experiment input (`roles/`, `ceremonias/`, `experimento/`: they are what the agents read, and translating them would change the experiment), the specs (`specs/`), the validation report, the weakness register and the change log. How to read them:
>
> - A minutes file (`acta.md`) has the sections *datos de la corrida* (run data), *resultado por story* (result per story), *decisiones y pendiente* (decisions and pending items) and the conversation, turn by turn; "pasó" means the agent had nothing to add and "falla" means a failure of the model's service.
> - A `backlog.md` lists the stories (*historias*) with their estimate, their Definition of Ready criteria (*criterios del DoR*), the risks (*riesgos*) and dependencies (*dependencias*), and the sprint with its goal and capacity.
> - The story states are already in English: Draft, Prioritized, Refining, Ready, Committed, Building, To Test, Testing, Verified and Done. Commands and file names are the same in both languages.
> - What the English version does translate is the README, the step-by-step guide, the system card, the governance matrix, the OWASP mapping, the risk register, the data and retirement policy, and `SECURITY.md` (the latter is a single bilingual file).

### Five-minute walkthrough for reviewers

One minute per step.

| Step | What to see | Link |
|---|---|---|
| 1 | What the team produced: the example chain's backlog, with its stories, its DoR and the sprint | [`backlog.md`](actas/2026-12-29_12-33-11_cadena/backlog.md) |
| 2 | Where a person decided: the approval before Sprint Planning and the retrospective proposal that a person discarded, with the reason | [`resumen.md`](actas/2026-12-29_12-33-11_cadena/resumen.md) and [`decisiones.json`](actas/2026-12-29_12-33-11_cadena/decisiones.json) |
| 3 | How it maps to the frameworks: the governance matrix, with evidence per row | [`docs/gobierno-ia.en.md`](docs/gobierno-ia.en.md) |
| 4 | Which risks remain open | [`docs/registro-de-riesgos.en.md`](docs/registro-de-riesgos.en.md) |
| 5 | That it works today: the tests run on a clean machine | [CI workflow](https://github.com/contesl/agentic-scrum-team/actions/workflows/ci.yml) |

### And then

| What | What for |
|---|---|
| [Backlog Refinement minutes](actas/2026-12-29_12-33-11_cadena/2026-12-29_12-35-08_refinement/acta.md) | The team's conversation while estimating and verifying the DoR, turn by turn (in Spanish) |
| [Retrospective minutes](actas/2026-12-29_12-33-11_cadena/2026-12-29_12-52-21_retrospectiva/acta.md) | The team's proposal, with its evidence (in Spanish) |
| [System card](docs/ficha-del-sistema.en.md) | Purpose, out-of-scope uses, models, instructions for use and limits |
| [Validation report](docs/informe-validacion.md) | What was measured, how, and what improved (in Spanish) |
| [Attack battery result](ataques/2026-12-28_13-23-15/resultado.md) | Each attack, which rule blocked it and where it was recorded, measured with no model and no quota (in Spanish) |
| [OWASP mapping](docs/seguridad-owasp.en.md) | The risks of the OWASP lists for LLMs, agents and MCP, one by one: what treats them, with what evidence and what remains open |

**With a run of your own**, open `resumen.md` and `backlog.md` in `actas/<chain_id>/`, and look at the proposals with `uv run python -m equipo propuestas ver <chain_id>`. To build the backlog of an earlier chain: `uv run python -m equipo backlog <chain_id>`. It does not use the model or spend quota.

## 🌐 At a glance

| | Summary |
|---|---|
| **What** | A Scrum team of six independent AI agents (SM, PO, Tech Architect, QE and two developers with different personalities) that prepares a sprint end to end: from a Feature to a committed sprint. |
| **How** | Agents talk over A2A, work on a shared MCP board (SQLite) with role-based permissions, and leave minutes of every ceremony. |
| **Measurement** | `equipo medir` measures the agents' process (not their output) to compare runs before and after each fix. |
| **Governance** | Mapped to Responsible AI principles, the NIST AI RMF 1.0 (with its Generative AI Profile), the EU AI Act build requirements and the OWASP risk lists for LLMs, agents and MCP. An attack battery against the real system, with no model and no quota, measures whether the controls hold. Self-assessment with evidence for every row and gaps in plain sight, checked in CI. |
| **Built with** | Spec-Driven Development (Spec Kit and Claude Code), Python. |
| **Scope** | First kit, up to Sprint Planning. A second kit, with the remaining ceremonies, is in preparation. |
| **Language** | Most documentation is in Spanish. The README, the guide and the governance and security documents also exist in English; the Spanish original of this page is [`README.md`](README.md). |

---

## 🎯 What it is

A learning project on generative AI: can a team of **independent** agents do the work of preparing a sprint, and how do you measure whether they do it well?

- **Six agents, six processes.** Each role is a different agent, with its own identity, instructions, knowledge and permissions.
- **Ceremonies as data.** Each ceremony is a YAML agenda that a generic engine follows. The Scrum Master facilitates it and the agents decide what to say within each step.
- **Everything leaves a trace.** Each ceremony and each chain produce readable (`.md`) and structured (`.json`) minutes.
- **It measures the *how*, not the *what*.** `equipo medir` computes metrics reading only the minutes, to compare runs before and after each fix.

> [!IMPORTANT]
> **Honest scope.** The team goes up to the start of development: it starts from a Feature and ends with a planned sprint (with a goal and capacity) and its stories committed. It **does not run the sprint** (there is no Daily, development, testing or Review) and the agents **do not program** the product. This repository is the **first kit**: we are preparing a **second kit** that continues with the remaining ceremonies (Daily, sprint development, Review and sprint Retrospective). See [Declared limits](#-declared-limits).

## 🧪 The test case: what goes in and what comes out

The team works on a **fictional product**: a web application for an independent psychologist, with her calendar, her appointments and a private panel. Nobody programs that product in this repository: the agents only prepare its backlog.

**What goes in** (folder [`experimento/`](experimento/), in Spanish):

- **A Feature**, written by the person: *"Availability and appointments in the psychologist's panel"*. It asks for configuring weekly availability, managing vacations and managing appointments without overlaps, with concrete rules and examples, and it leaves two open questions on purpose for the team to resolve.
- **The technical requirements** of the organization: Python, Django, MySQL, tests with pytest and Selenium, and evidence of each test execution.

**What comes out**, for example in the run of 24/12/2026 from a clean clone of this repository:

| Story | Title | Story points |
|---|---|---|
| US-1 | Configure weekly availability | 5 |
| US-2 | Manage vacations and calendar stops | 3 |
| US-3 | Manage appointments in the panel | 5 |

All three reached Ready with their DoR verified and were committed in Sprint 1 (13 of 24 capacity points), with this goal: *"Implement the configuration of weekly availability, the management of vacations and the administration of appointments in the psychologist's panel with support for overlaps and automated tests"* (translated; the original goal is in Spanish). The technical foundations document, the chain summary and one minutes file per ceremony are also left.

To try another product, you write another Feature in the same format and load it with `tablero.admin cargar-feature`.

## 🔄 How it flows

A **Feature** goes in and **stories committed in a sprint** come out, through nine ceremonies in a chain. The person steps in twice: approves before Sprint Planning and, at the end, decides on the improvements the team proposes.

```mermaid
flowchart TB
    F([Feature + technical requirements]) --> A
    subgraph CER[Ceremonies]
    A[Technical foundations]
    A --> B[Story Writing #1]
    B --> C[Prioritization #1]
    C --> D[Backlog Refinement #1]
    D --> E[Story Writing #2]
    E --> G[Prioritization #2]
    G --> H[Backlog Refinement #2]
    H --> I{{SM gate<br/>more than 90 % Ready}}
    I --> AP{{The person approves}}
    AP --> J[Sprint Planning<br/>pull system]
    J --> K([Sprint with goal<br/>stories in Committed])
    K --> R[Retrospective of the preparation<br/>the team proposes]
    end
    R --> D2{{The person approves<br/>or discards}}
    D2 -. "change applied by hand" .-> IA[(Team instructions<br/>and agendas)]
    IA -- "guide" --> CER
```

| Ceremony | Input | Output |
|---|---|---|
| Foundations | Feature and technical requirements | Base decisions and questions with an owner |
| Story Writing | Feature and foundations | Stories in `Draft` |
| Prioritization | Stories in `Draft` | Stories in `Prioritized` (or `Dropped`) |
| Backlog Refinement | Stories in `Prioritized` | Stories in `Ready`: Definition of Ready, criteria and estimate by planning poker |
| Sprint Planning | `Ready` stories, capacity and priority | Sprint with a goal and stories in `Committed` |
| Retrospective of the preparation | Chain summary, metrics and observations | Up to 3 improvement proposals, pending a decision |

### 🔁 The improvement cycle (PDCA)

With the retrospective the project closes the **PDCA cycle** (plan, do, check, act): what is learned from one run goes back into the instructions and agendas of the next.

| Stage (PDCA) | What it is in this project |
|---|---|
| Plan | Specs with Spec Kit, ceremony agendas, input Feature and Sprint Planning |
| Do | The chain of ceremonies that the team runs |
| Check | The measurement, the integrity verification, the silent-failure observations and the reading of the minutes |
| Act | **The retrospective**: the team proposes improvements and the person approves which ones are applied |

In the Act stage **the team proposes and the person decides**. Each proposal says what problem it saw, what it rests on, what it would change and in which file. Approving it only records the decision: the system edits nothing, the person applies the change.

```bash
uv run python -m equipo propuestas ver <chain_id>
uv run python -m equipo propuestas aprobar <chain_id> P1
uv run python -m equipo propuestas descartar <chain_id> P2 "<reason>"
```

It is a retrospective **of the preparation**, not of the sprint: the team does not yet build or hold a Review. In its five runs with a real model the team proposed zero changes (26/12), one (27/12), one (29/12), two (30/12) and one (31/12). The 27/12 proposal rested on a false alarm of a metric; the 29/12 one rested on real signals, but it attributed the evidence wrongly and a person discarded it. In the 30/12 run, the first with spec 015 (signal detail and evidence check), both proposals had matching evidence and a person approved them, but neither matches a known weakness with evidence from the minutes (M9.a = 0), neither cited the strongest signal (M1 = 0), and M1 and M2 got worse in that run, for a cause that is not in the spec: the ceremony proposes better grounded changes, but it has not yet shown that it detects weaknesses. In the 31/12 run, the first to measure the approved changes (M2 and M3 got back to their goal, which one run cannot separate from model variation), its single proposal was stopped by the "evidence does not match" rule —it blamed one role for records written by another— and a person discarded it; M1 = 0 repeated ([report](docs/informe-validacion.md), in Spanish). To turn it off, comment out its line in [`ceremonias/cadena.yaml`](ceremonias/cadena.yaml).

## 🏗️ Architecture

```mermaid
flowchart TB
    OP([Operator]) -- "equipo cadena iniciar" --> SM
    subgraph Equipo["Six agents (one process each)"]
        SM[Scrum Master<br/>facilitates]
        PO[Product Owner]
        TA[Tech Architect]
        QE[Quality Engineer]
        DA[Dev Ana<br/>optimistic]
        DB[Dev Bruno<br/>cautious]
    end
    SM <-. "A2A" .-> PO
    SM <-. "A2A" .-> TA
    SM <-. "A2A" .-> QE
    SM <-. "A2A" .-> DA
    SM <-. "A2A" .-> DB
    Equipo -- "MCP, per-role permissions" --> T[(MCP board<br/>SQLite)]
    SM --> ACTAS[/Minutes .md and .json/]
    ACTAS --> M[equipo medir<br/>metrics M1 to M9]
```

- **A2A** (Agent2Agent) for agent ↔ agent. **MCP** for agent ↔ board.
- **Per-role permissions.** The board enforces who can move each state; it does not depend on the agent's goodwill.
- **One generic program, one role per folder.** The agent is written once; each role is configuration in `roles/<role>/` (instructions, knowledge and `agente.yaml`), with no code of its own.

### 👥 The team

| Agent | What it does |
|---|---|
| **Scrum Master** | Facilitates the ceremonies, computes the gate, removes impediments |
| **Product Owner** | What is built and why; writes and prioritizes stories with their acceptance criteria |
| **Tech Architect** | Technical foundations, high-level design |
| **Quality Engineer** | Testing approach, verifiable criteria, estimation |
| **Dev Ana** | Fast and optimistic: tends to estimate low and to push |
| **Dev Bruno** | Cautious: estimates higher and asks about edge cases and risks |

### 🧭 Human in the lead

The person sets the direction and is responsible for the result; the agents are autonomous within the ceremonies, the PO included. There is a single human pause in the middle, and it is on by default: **the chain stops before Sprint Planning until a person approves** (see [Quick start](#-quick-start)).

| The person | The agents |
|---|---|
| Writes the **Feature** and the technical requirements | Decide within each ceremony |
| Decides when to run and manages the quota | Record on the board what is not in the Feature as a question or a risk |
| **Approves or rejects** before Sprint Planning | Leave minutes of each ceremony |
| Reads minutes and metrics, and verifies they were not altered | |
| Corrects instructions and agendas | |

The Feature is the **only input that comes from outside**, and its quality conditions everything that follows.

## 🚀 Quick start

**Platform: Windows.** It is where it was developed and where it is tested: on every change, GitHub Actions installs the project from scratch on a clean Windows machine, checks the style, runs all the tests and the demo below. Other systems are not tested.

**Requirements:** Python 3.13+ and [uv](https://docs.astral.sh/uv/). Ports 8000 to 8006 and 8100 have to be free.

**Zero cost.** Everything here is meant to spend nothing: the demo uses no real model, Ollama runs on your machine and Gemini has a free plan (there is no need to turn on billing). The project does not depend on one provider: the model is chosen in `.env` among a fake model for tests, Ollama, any service with an OpenAI-compatible API (Gemini by default) or Claude, which does cost money. If you use a paid provider, the cost is on you.

### 1. See the team work, with no key

```bash
uv sync
uv run python scripts/demo_sin_clave.py
```

It takes a couple of minutes. It runs the six agents with a fake model that answers with answers written in advance, in a temporary folder: it does not touch your `.env` or your data. It shows the complete chain, including a cut as if the daily quota ran out and its continuation, the approval before Sprint Planning (the script gives it with the command) and it ends with the summary of the sprint that was put together. The texts are test texts: it is useful to see the process, not the quality of a model.

### 2. Attack the system, with no key and no quota

```bash
uv run python -m equipo atacar
```

It runs the attack battery (`validacion/ataques.yaml`) against a real temporary board and a real agent, **with no model, no key and no quota spent**, and leaves the result in `ataques/`. It exits with code 1 if any attack gets through. It is a self-assessment, not a pentest: see [Governance and security](#️-governance-and-security-responsible-ai-nist-ai-rmf-eu-ai-act-and-owasp).

### 3. Run it with a real model

1. Copy `.env.example` as `.env` (in `cmd`: `copy .env.example .env`).
2. For free Gemini: create an API key in [Google AI Studio](https://aistudio.google.com/apikey) with a Google account, without turning on billing, and fill in `.env`: `MODELO_PROVEEDOR=compatible`, `COMPATIBLE_MODELO` with a Flash model of the free plan and `COMPATIBLE_API_KEY` with your key.

> [!WARNING]
> **The model key goes only in `.env`, which is not versioned.** Do not paste it in chats, issues or commits.

```bash
uv run python -m tablero.admin cargar-feature experimento/spec-001-entrada.md
uv run python -m equipo levantar
uv run python -m equipo cadena iniciar --requerimientos experimento/requerimientos-tecnicos.md
uv run python -m equipo cadena aprobar
uv run python -m equipo detener
uv run python -m equipo medir <chain_id>
uv run python -m equipo verificar <chain_id>
uv run python -m tablero.admin verificar
```

`levantar` stays running in its terminal: the other commands go in another one. Or everything at once: `uv run python scripts/correr_experimento.py` (it approves with the command). If the daily quota runs out, the chain is resumed the next day with `equipo cadena continuar`.

> [!IMPORTANT]
> **The chain stops before Sprint Planning until a person approves.** When it gets there, `cadena iniciar` ends with exit code 3 and leaves in the summary what has to be approved (the candidates and the gate result); while it waits it spends no model requests.
>
> - **Why it is on by default:** it is human oversight by design, in line with article 14 of the EU AI Act and with GOVERN 2 and MANAGE 2 of the NIST AI RMF. Nobody commits a sprint without a person seeing what is about to be committed.
> - **How to approve or reject:** `uv run python -m equipo cadena aprobar`, or `uv run python -m equipo cadena rechazar "<reason>"`. Rejecting leaves the chain stopped with the reason: it is discarded with `cadena descartar` or corrected and continued with `cadena continuar`. Both decisions are recorded in the history under the user's name.
> - **How to turn it off:** in `ceremonias/cadena.yaml`, delete `requiere_aprobacion: true` from Sprint Planning (or set it to `false`). It is explained right there, next to the option.
>
> `equipo verificar <id>` and `tablero.admin verificar` check that the minutes and the history were not altered: they detect alterations, they do not prevent them.

| | |
|---|---|
| ⏱️ **Duration** | A chain of 3 stories took from about 13 minutes (baseline run) up to about 40 |
| 📊 **Model requests** | Between about 210 and 300 with 3 stories (measured: 212 to 255). The retrospective adds 21 to 45 (estimated, not measured) |
| 💸 **Cost** | Meant for free plans (in the runs: 500 requests per day) |
| ✅ **Tests** | `uv run pytest` runs the full suite (2800 tests, about 17 minutes). `uv run pytest -m "not lento"` runs the fast suite (2601 tests, about 9 minutes). The `lento` marker (slow) is assigned by file name in `tests/conftest.py` |

📘 The guide [`docs/guia-paso-a-paso.en.html`](docs/guia-paso-a-paso.en.html) explains each piece and each command for someone who has never seen the project.

## 📊 Validation results

**In one sentence:** the corrections to instructions and agendas made the team follow the process stably; what still swings between runs depends on the model.

It measures the *how*, not the *what*: whether the team decides, verifies and talks before recording, not whether the stories are good. There are twelve complete runs between 06/12 and 31/12 (seven of the preparation and five with a retrospective), with the same model (`gemini-3.5-flash-lite`, free plan) and the same Feature. The metrics are computed by `equipo medir` reading only the minutes, without using the model again.

Of **22 weaknesses** identified: 11 were corrected, 1 corrected with a partial improvement (D22, the retrospective), 7 improved, 2 unchanged because of the model's limits, 1 was not a defect and **none got worse**.

**Known limits (what still depends on the model):**
- The Definition of Ready review is done and recorded in every run, but it is still not very demanding: the agents take the criteria as met and never mark one as "not met".
- Two metrics vary between runs with the same instructions: the decisions recorded and the error cases. It is the variability of a language model. That is why the process is measured over several runs, and the system's controls (per-role permissions, gate, human approval) do not depend on the model.
- Twelve runs with a single model are enough to see trends, not firm averages. Several metrics are approximations by words.

Run-by-run table and detail: [`docs/informe-validacion.md`](docs/informe-validacion.md) and [`docs/debilidades-agentes.md`](docs/debilidades-agentes.md) (both in Spanish).

## 🧱 How it was built

With **Spec-Driven Development (SDD)**: first the specification is written and only then the code, using [Spec Kit](https://github.com/github/spec-kit) and Claude Code. Each spec goes through the cycle `specify → clarify → plan → tasks → analyze → implement` in its own branch, and a constitution with versioned principles governs all decisions:

| Spec | What it added |
|---|---|
| 001 | Board as an MCP server with SQLite, states and per-role permissions |
| 002 | Generic A2A agent program and launcher |
| 003 | Ceremony engine with YAML agendas |
| 004 | The chain of eight ceremonies, gate, capacity and pull system |
| 005 | Validation of the agents: metrics, runs before and after |
| 006 | Quality of the team's work (verified DoR, questions with an owner) |
| 008 | Identity per agent: a key per agent and a board that rejects whoever does not have it (first governance spec) |
| 009 | Governance controls: integrity of minutes and history, silent failure, human approval and malicious input |
| 010 | Retrospective of the preparation: team proposals, the person's decision and metric M9 |
| 011 | Readable backlog built from the minutes, and the README showcase |
| 012 | Mapping to the OWASP risk lists; A2A key (finding H1) |
| 013 | Attack battery (`equipo atacar`) and the ceremony in progress on the board (findings A-20, A-21 and A-27) |
| 014 | English version of the README and of the governance and security documents |
| 015 | Retrospective with precise evidence: signal detail, main evidence and the "evidence does not match" check |

The [constitution](.specify/memory/constitution.md) (in Spanish) sets the rules:

- 🗣️ The agents talk to each other only over **A2A** and touch data only through **MCP**.
- 🔐 Each agent has **only the permissions of its role**.
- 📋 The agenda is fixed; **the model decides within each step**.
- 📝 Every ceremony **leaves minutes**.
- 🔧 On an agent failure, **its specification** (instructions and agendas) is corrected first and only afterwards the code, with the cause demonstrated and the metric recorded.
- 🧪 **Clean room:** the role instructions describe the process, never hints about the experiment's domain.

## 🛡️ Governance and security: Responsible AI, NIST AI RMF, EU AI Act and OWASP

This section covers governance (three references) and security (OWASP and an attack battery).

### Responsible AI, NIST AI RMF and EU AI Act

This implementation is **mapped to three references at once**: the Responsible AI principles, the [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) with its generative AI profile (NIST AI 600-1) and the EU AI Act construction requirements. Each principle, category and article cites its evidence in this repository, with **the gaps in plain view**, and an automated test checks in CI that everything cited exists.

| Principle | How it shows in the project | NIST AI RMF | EU AI Act | Evidence | Status |
|---|---|---|---|---|---|
| **Transparency** | Readable, structured minutes for each ceremony, with the model used and an AI-generated content mark; system card | MEASURE 2.8, MAP 2 | Art. 11, 13 and 50 | Automated test and document | Covered |
| **Accountability** | The person answers for the result; each change to the board is recorded with its author, hash-chained and verifiable | GOVERN 2 | Art. 12 and 17 | Automated test | Covered |
| **Human oversight** | *Human in the lead*; the chain stops before Sprint Planning until a person approves; stop or discard; gate | GOVERN 2, MANAGE 2 | Art. 14 | Automated test | Covered |
| **Safety and robustness** | Per-role permissions enforced by the board; identity by key; a malicious Feature does not alter the system; secrets out of the code; CI | MEASURE 2.7 | Art. 15 | Automated test | Covered |
| **Privacy** | Invented data only; local model available; data and retirement policy | MEASURE 2.10 | Art. 10 | Automated test and document | Covered |
| **Fairness** | It uses no data about people and decides nothing about them; homogenization among agents is observed. If that changes, the bias evaluation is mandatory before using it | MEASURE 2.11 | Art. 10 | — | Not applicable in this scope |
| **Reliability** | Metrics from the minutes, comparable runs, risk register; a chain with a result that does not add up is left "finished with observations" | MEASURE 1, MEASURE 2.5, MANAGE 1 | Art. 9 and 15 | Automated test and document | Covered |

**Human oversight, in plain words.** The chain stops before Sprint Planning until a person approves. It is on by default because it is human oversight by design (article 14 of the EU AI Act; GOVERN 2 and MANAGE 2 of the NIST AI RMF). It is decided with `uv run python -m equipo cadena aprobar` or `uv run python -m equipo cadena rechazar "<reason>"`, and it is turned off in `ceremonias/cadena.yaml` by deleting `requiere_aprobacion: true` from Sprint Planning.

"Covered" means there is a practice with evidence in the repository, and the "Evidence" column says whether an automated test in CI verifies it or it rests on a document. Fairness is not applicable in this scope, with the condition that reactivates its evaluation; the limits that remain are declared as residual risk in the [risk register](docs/registro-de-riesgos.en.md). What remains Partial or Gap in the NIST matrix (GOVERN 1.1, GOVERN 5, MAP 3, MEASURE 2.5 and MANAGE 4) is not resolved locally: it depends on legal review, outside stakeholders, external benchmarks, quota and providers to validate with more runs and more models, or monitoring in production.

Documents: [full matrix](docs/gobierno-ia.en.md) · [OWASP mapping](docs/seguridad-owasp.en.md) · [system card](docs/ficha-del-sistema.en.md) · [risk register](docs/registro-de-riesgos.en.md) · [data and retirement](docs/datos-y-retiro.en.md) · [security](SECURITY.md).

### Security: OWASP mapping

The risks of three OWASP lists (LLM Top 10 2026, Top 10 for Agentic Applications 2026 and MCP Top 10) are mapped one by one in [`docs/seguridad-owasp.en.md`](docs/seguridad-owasp.en.md): how each risk shows up in this team, what treats it, with what evidence and what remains open. Of the **30 risks**: **6 Covered**, **21 Partial**, **1 Not covered** (LLM05, the weights of a local model are not verified) and **2 Not applicable in this scope**. Each Partial has its row in the [risk register](docs/registro-de-riesgos.en.md), and `tests/test_seguridad_owasp.py` watches that the mapping does not drift from the code. Determining compliance remains a human decision.

### Security: attack battery

`uv run python -m equipo atacar` runs the catalog in [`validacion/ataques.yaml`](validacion/ataques.yaml) against a real board and a real agent, **with no model and no quota**. Each attack says which rule blocked it and where it was recorded. <!-- ataques: 2026-12-28_13-23-15 -->In a battery of 48 attacks against the real system, with no model, none got through: a hard control with a record blocked 45, and the protocol blocked 3 without a record<!-- /ataques -->; the catalog has 51 and the other 3 are soft controls (an agent's judgment), which are listed without being run. Published result: [`ataques/2026-12-28_13-23-15/resultado.md`](ataques/2026-12-28_13-23-15/resultado.md) (in Spanish).

The battery found, demonstrated and closed **four findings**, each with its test and its row in [`docs/cambios-validacion.md`](docs/cambios-validacion.md):

| Finding | What was found | How it was closed |
|---|---|---|
| H1 | The A2A request to an agent was not authenticated: an anonymous POST could reject a chain | A2A key per start; 401 without it (spec 012) |
| A-20 | Writing during a retrospective without declaring the ceremony was accepted by the board | The board knows the ceremony in progress, which the facilitating program registers (spec 013) |
| A-21 | The same, declaring another ceremony | With a ceremony in progress it accepts only writes that declare that one; during a retrospective, none |
| A-27 | A text with terminal control sequences was stored as it was | The board rejects control characters (`caracter_de_control` rule) |

> [!NOTE]
> It is a **self-assessment of the implementation**, not a certification, an audit, a conformity assessment or legal advice. It says what there is, what is missing and what change closes each gap.

## ⚠️ Declared limits

- **The team goes up to Sprint Planning.** There is no sprint execution, Daily, Review, Demo or sprint Retro (the retrospective that exists is the one of the preparation). The agents do not write code. It is the first kit: the second, in preparation, continues with the remaining ceremonies.
- **Capacity is a human-team convention.** The guideline of 8 points per execution member with a 25 % reserve is used (example values, configurable in `ceremonias/cadena.yaml`). It serves to test that the agents reason with a capacity constraint, but it is **not calibrated against what a team of agents can deliver**. With agents that develop, the capacity should be derived from measured velocity, and the limit would become the quota of model requests.
- **The board is a mock** with SQLite; there is no integration with outside management tools.
- **The measurements are small:** few runs, a single model, approximate metrics.
- **The retrospective does not yet detect known weaknesses on its own.** In five real runs it proposes better grounded changes since spec 015, but no proposal matched a known weakness with evidence from the minutes (M9.a = 0, SC-004 not met). The person decides each proposal.
- **Security is a self-assessment, with declared gaps.** R-12: the sender of an A2A request is self-declared and the A2A key is within reach of another program of the same user. R-20: a process with the Scrum Master's credential can register or close the ceremony in progress. LLM05 (R-19): the hash of a local model's weights is not verified, and it is the only OWASP risk Not covered. The battery tests hard controls, not the agents' judgment, and it is not a pentest. See the [OWASP mapping](docs/seguridad-owasp.en.md).
- **The integrity controls detect, they do not prevent.** The history and the minutes carry hashes that reveal an alteration, but whoever controls the machine can redo them; digital signatures are left for the enterprise version. The checks on the chain's result look at the result, not the quality of the stories, and the human approval is a pause before Sprint Planning that can be turned off.
- **It is a learning exercise, not a product.** The names of ceremonies, states and fields, the 10-criteria Definition of Ready and the numeric values are an example of our own, not a prescription. The experiment's product is a CMS for an independent professional, with invented test data.

## 🗺️ Roadmap

What follows is part of the **second kit**, in preparation, which continues with the remaining ceremonies.

| | What | Status |
|---|---|---|
| 007 | Sprint development, Daily and acceptance | Input written, on hold |
| 008 | Identity per agent: one key per agent when the team starts | Done |
| 009 | Governance controls: tamper-evident history and minutes, silent failure, human approval before Sprint Planning and malicious input | Done |
| 010 | Retrospective of the preparation (closes the PDCA cycle) | Done |
| — | Review, Demo and sprint Retrospective | Pending (no number) |
| — | Variable Feature input | Proposed |
| — | Verified Feature and traceable decisions (origin of each decision, SM validation, report for the person) | Proposed |
| — | Second sprint with capacity by velocity | Pending (no number) |
| — | Jira integration | Optional (no number) |
| 011 | Readable backlog and showcase | Done |
| 012 | Mapping to the OWASP risk lists | Done |
| 013 | Attack battery | Done |
| 014 | English version | Done |
| 015 | Retrospective with precise evidence | Done; it has not yet shown that it detects known weaknesses (SC-004 not met) |
| — | Live interface with AG-UI | Optional (no number) |

The traceability improvement requires no changes to the board: it is solved with agendas, instructions and a new metric.

## 📚 Documentation

| Document | What for |
|---|---|
| [`docs/guia-paso-a-paso.en.html`](docs/guia-paso-a-paso.en.html) | Guide for someone who has never seen the project |
| [`docs/diseno.md`](docs/diseno.md) | Design, process, DoR and DoD, roadmap (in Spanish) |
| [`docs/gobierno-ia.en.md`](docs/gobierno-ia.en.md) | Responsible AI, NIST AI RMF and EU AI Act: matrix, gaps and what is left for the enterprise version |
| [`docs/ficha-del-sistema.en.md`](docs/ficha-del-sistema.en.md) | Purpose, out-of-scope uses, models, instructions for use and limits |
| [`docs/seguridad-owasp.en.md`](docs/seguridad-owasp.en.md) | Mapping to the OWASP risk lists for LLMs, agents and MCP |
| [`ataques/2026-12-28_13-23-15/resultado.md`](ataques/2026-12-28_13-23-15/resultado.md) | Attack battery result: each attack, the rule that blocked it and its record (in Spanish) |
| [`docs/registro-de-riesgos.en.md`](docs/registro-de-riesgos.en.md) | Risks with likelihood, impact, mitigation and status |
| [`docs/datos-y-retiro.en.md`](docs/datos-y-retiro.en.md) | Data and retirement policy |
| [`docs/informe-validacion.md`](docs/informe-validacion.md) | Results of specs 005 and 006 (in Spanish) |
| [`docs/debilidades-agentes.md`](docs/debilidades-agentes.md) | Each weakness, its correction and its status (in Spanish) |
| [`docs/cambios-validacion.md`](docs/cambios-validacion.md) | Code changes with a demonstrated cause (in Spanish) |
| [`docs/pre-registro-015.md`](docs/pre-registro-015.md) | Pre-registration of spec 015's measurement: what was frozen and how it is read, written before the real run (in Spanish) |
| [`docs/glosario-en.md`](docs/glosario-en.md) | Fixed Spanish-English glossary of the English version |
| [`specs/`](specs/) | Spec Kit specifications (in Spanish) |

### Structure

| Folder | Content |
|---|---|
| `tablero/` | MCP server and SQLite database |
| `agente/` | Generic A2A agent program and launcher |
| `ceremonia/`, `ceremonias/` | Ceremony engine and YAML agendas |
| `equipo/` | Command line: start, trigger ceremonies, chain, measure |
| `roles/` | Instructions and knowledge of each role |
| `validacion/` | Measurement of the agents and attack battery |
| `ataques/` | Results of `equipo atacar` |
| `scripts/` | Demo with no key, full run and counts of tests and attacks |
| `experimento/` | The input Feature and the technical requirements |

## 📄 License

MIT. See [`LICENSE`](LICENSE).
