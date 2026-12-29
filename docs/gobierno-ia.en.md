# AI governance: Responsible AI, NIST AI RMF and EU AI Act

Version 3.1, 26/12/2026. Scope: this implementation, as it is in the repository (first kit, up to
Sprint Planning).

## What this document is and is not

- It **is** a self-assessment of the implementation against three references: the Responsible AI
  principles, the [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) (voluntary use) with
  its generative AI profile (NIST AI 600-1), and the requirements of the EU AI Act (Regulation (EU)
  2024/1689) that refer to how a system is built. Each row cites evidence that can be opened in the
  repository, and the test `tests/test_gobierno_ia.py` checks that what is cited exists. The gaps
  are in plain view.
- It is **not** a certification, an audit, a conformity assessment or legal advice.
- It **does not cover** how an organization would use it: the classification of a specific use and
  the obligations of whoever deploys it are out of scope (see `docs/ficha-del-sistema.en.md`).
- NIST reports that AI RMF 1.0 is under revision: this mapping is against version 1.0.

The summaries of principles, categories and articles are our own. The official text is in the
sources. The **Status** column uses: **Covered** (a practice with evidence; the limits that remain
are declared as residual risk in `docs/registro-de-riesgos.en.md`), **Partial** (an incomplete
practice, or one that depends on something that is not in this implementation), **Gap** (no
practice yet) and **Not applicable**. Evidence with commands uses the form `equipo <command>`,
which corresponds to `uv run python -m equipo <command>`.

## Governance documents

| Document | What for |
|---|---|
| `docs/ficha-del-sistema.en.md` | Purpose, out-of-scope uses, components, models, instructions for use, oversight, limits |
| `docs/registro-de-riesgos.en.md` | Risks with likelihood, impact, mitigation and status |
| `docs/seguridad-owasp.en.md` | Mapping, risk by risk, to the OWASP lists for LLMs, agents and MCP (spec 012) |
| `docs/datos-y-retiro.en.md` | What data goes in, where it goes, how long it is kept and how the system is retired |
| `SECURITY.md` | How to report a problem and what to do in an incident |
| `docs/debilidades-agentes.md` | Weaknesses of the agents, run by run (in Spanish) |

## Responsible AI principles

The seven principles that most responsible AI frameworks share, with this implementation's practice
and its correspondence in NIST and in the EU AI Act.

| Principle | Project practice | Evidence | Type of evidence | NIST AI RMF | EU AI Act | Status |
|---|---|---|---|---|---|---|
| Transparency | Each ceremony leaves a readable, structured minutes file, with the model used; the system card describes the system and its limits | `ceremonia/acta.py`, `docs/ficha-del-sistema.en.md` | Automated test and document | MEASURE 2.8, MAP 2 | Art. 11, 13 and 50 | Covered |
| Accountability | The person is responsible for the result; each change to the board is in the history with its author (checked with their key) and chained with a hash; the minutes of a closed chain carry their fingerprint (not so `metricas.json`, `metricas.md`, `comparacion.json` or `comparacion.md`, derived files that `equipo medir` regenerates; `backlog.md`, which the chain writes on close and which is in the fingerprints, is compared without the retrospective line, because that line tells what the person decides after the close, like `decisiones.json`) and the history its anchor, and two commands verify that nothing changed; approving or rejecting is recorded under the user's name | `docs/diseno.md`, `tablero/servicio.py`, `tablero/claves.py`, `tablero/integridad.py`, `ceremonia/huellas.py`, `ceremonia/backlog.py`, `tests/test_integridad_historial.py`, `tests/test_verificar_comando.py`, `tests/test_decision_cadena.py`, `tests/test_backlog_comando.py` | Automated test | GOVERN 2 | Art. 12 and 17 | Covered |
| Human oversight | Human in the lead; a chain can be stopped or discarded; the chain stops before Sprint Planning until a person approves or rejects (it is on by default and is turned off in `ceremonias/cadena.yaml`); the SM's gate stops Sprint Planning | `equipo detener`, `equipo cadena`, `ceremonias/cadena.yaml`, `ceremonia/compuerta.py`, `tests/test_aprobacion_cadena.py` | Automated test | GOVERN 2, MANAGE 2 | Art. 14 | Covered |
| Safety and robustness | Per-role permissions enforced by the board; each agent proves its identity with a key per start; a Feature with malicious instructions, obeyed by the fake model, does not alter the system (the board rejects what is not of the role and the engine skips no step and no gate); secrets only in `.env`; CI on a clean machine | `tablero/reglas.py`, `tablero/claves.py`, `tests/test_identidad.py`, `tests/test_claves_no_se_filtran.py`, `tests/test_entrada_maliciosa.py`, `.env.example`, `.github/workflows/ci.yml` | Automated test | MEASURE 2.7 | Art. 15 | Covered |
| Privacy | Invented data only; local model available; data and retirement policy | `docs/datos-y-retiro.en.md`, `tests/test_sala_limpia.py` | Automated test and document | MEASURE 2.10, GOVERN 1.7 | Art. 10 | Covered |
| Fairness | It uses no data about people and decides nothing about them, so there is no bias over groups of people to evaluate. Homogenization among agents is observed with the second round of the planning poker. Condition declared in the system card: if the system comes to touch data or decisions about people, the bias evaluation is mandatory before using it | — | — | MEASURE 2.11 | Art. 10 | Not applicable |
| Reliability | Metrics from the minutes, comparable runs, risk and weakness registers; a chain whose result does not add up is left "finished with observations" and the command exits with an error. Retrospective of the preparation at the end of the chain: the team proposes improvements and the person decides. Limits: the validation was done with ten runs of a single model, and in the three real runs with a retrospective it proposed zero changes, one based on a false alarm of a metric and one based on real signals but with the evidence wrongly attributed, which the person discarded | `docs/informe-validacion.md`, `docs/registro-de-riesgos.en.md`, `ceremonia/observaciones.py`, `tests/test_observaciones.py`, `ceremonias/retrospectiva.yaml`, `tests/test_retrospectiva.py` | Automated test and document | MEASURE 1, MEASURE 2.5, MANAGE 1 | Art. 9 and 15 | Covered |

Six of the seven principles are Covered and Fairness is not applicable in this scope, with the
condition that reactivates its evaluation. The "Type of evidence" column distinguishes what an
automated test in CI verifies from what rests on a document. The limits that remain are declared as
residual risk in `docs/registro-de-riesgos.en.md`.

## NIST AI RMF matrix

| Category | What it asks (summary) | Project practice | Evidence | Status |
|---|---|---|---|---|
| GOVERN 1 | Policies, processes and practices to map, measure and manage AI risks | Constitution with principles, semantic versioning and amendment rules; each plan is checked against it | `.specify/memory/constitution.md`, `docs/diseno.md` | Covered |
| GOVERN 1.1 | Legal and regulatory requirements understood and documented | This document gathers the EU AI Act requirements for the implementation; legal review of a specific use is out of scope | `docs/gobierno-ia.en.md`, `docs/ficha-del-sistema.en.md` | Partial |
| GOVERN 1.6 | Inventory of AI systems | System card with agents, components, models and providers; the model is recorded in each minutes file | `docs/ficha-del-sistema.en.md`, `config/equipo.yaml` | Covered |
| GOVERN 1.7 | Safe retirement of AI systems | Procedure to stop the system, delete data and revoke keys | `docs/datos-y-retiro.en.md` | Covered |
| GOVERN 2 | Clear responsibilities and lines of communication | Human in the lead; per-role permissions enforced by the board server; each agent's identity is checked with a key generated when the team starts | `docs/diseno.md`, `tablero/reglas.py`, `tablero/claves.py`, `tests/test_identidad.py` | Covered |
| GOVERN 3 | Diversity and inclusion processes of the workforce | Individual project, no workforce | — | Not applicable |
| GOVERN 4 | A culture that considers and communicates AI risk | Declared limits, risk and weakness registers, a channel to report problems | `README.en.md`, `docs/registro-de-riesgos.en.md`, `SECURITY.md` | Covered |
| GOVERN 5 | Robust engagement with the relevant AI actors | No outside stakeholders: the team does not reach Review or Demo | — | Gap |
| GOVERN 6 | Risks of third-party software and data | Data policy with the provider's terms; pinned dependencies; CI on a clean machine | `docs/datos-y-retiro.en.md`, `uv.lock`, `.github/workflows/ci.yml` | Covered |
| MAP 1 | Context established and understood | Context, scope and limits written before the code | `.specify/memory/constitution.md`, `README.en.md` | Covered |
| MAP 2 | Categorization of the system | Purpose, components and out-of-scope uses in the system card | `docs/ficha-del-sistema.en.md` | Covered |
| MAP 3 | Capabilities, intended use and costs compared with benchmarks | Each run is compared with a baseline of its own; there is no external benchmark | `docs/informe-validacion.md`, `docs/ficha-del-sistema.en.md` | Partial |
| MAP 4 | Risks and benefits of all components, including third-party ones | Risk register with origin in NIST AI 600-1, including the value chain | `docs/registro-de-riesgos.en.md` | Covered |
| MAP 5 | Impacts on people, groups and society characterized | Out-of-scope uses declared; the impact of each risk recorded | `docs/ficha-del-sistema.en.md`, `docs/registro-de-riesgos.en.md` | Covered |
| MEASURE 1 | Appropriate methods and metrics, identified and applied | Nine metrics computed only from the minutes, with no model, repeatable | `validacion/metricas.py`, `equipo medir` | Covered |
| MEASURE 2.1 | Test sets, metrics and tools documented | Methodology and results written; automated tests with a fake model | `docs/informe-validacion.md`, `tests/test_cadena_punta_a_punta.py` | Covered |
| MEASURE 2.5 | The system is valid and reliable | Metrics from the minutes and comparable runs; a chain that ends with a result that does not add up is detected with five checks on the result and is not left "finished". Validation with more runs and more models is missing: today there are ten runs of a single model and one metric swings between runs, and extending it depends on the quota and on outside providers (see `docs/informe-validacion.md` and R-02 of the risk register) | `docs/informe-validacion.md`, `ceremonia/observaciones.py`, `tests/test_observaciones.py` | Partial |
| MEASURE 2.7 | Security and resilience evaluated | The finding of the scale test of 23/12 (an outside client impersonated the PO, R-03) became a test that repeats itself, and another checks that no key reaches minutes, logs or output; a Feature with malicious instructions and a model that obeys does not alter the system: six out-of-role attempts rejected by the board and recorded, with no step or gate skipped (R-04). The limits that remain are in the risk register | `tests/test_identidad.py`, `tests/test_claves_no_se_filtran.py`, `tests/test_entrada_maliciosa.py` | Covered |
| MEASURE 2.8 | Transparency and accountability risks examined | Readable, structured minutes per ceremony: who said what and what changed on the board | `ceremonia/acta.py`, `ceremonia/acta_cadena.py` | Covered |
| MEASURE 2.10 | Privacy risk examined | Data policy: what goes out to the provider, retention and retirement; no personal data by design | `docs/datos-y-retiro.en.md`, `tests/test_sala_limpia.py` | Covered |
| MEASURE 2.11 | Bias and fairness evaluated | It uses no data about people and decides nothing about them: there is no bias over groups of people to evaluate. Homogenization among agents is observed with the second round of the poker. If the system comes to touch data or decisions about people, the bias evaluation is mandatory before using it (condition in `docs/ficha-del-sistema.en.md`) | — | Not applicable |
| MEASURE 3 | Mechanisms to track risks over time | Risk and weakness registers with status; change log of code with demonstrated cause; retrospective of the preparation, with proposals that cite evidence from the chain and stay pending until the person decides, and metric M9, which compares them with the known weaknesses (in the only real run there were no proposals) | `docs/registro-de-riesgos.en.md`, `docs/debilidades-agentes.md`, `ceremonia/retrospectiva.py`, `validacion/metricas.py`, `tests/test_metricas_retrospectiva.py` | Covered |
| MEASURE 4 | The effectiveness of measurement is collected and evaluated | Spec 006 replaced two metrics that did not discriminate with others that do | `docs/informe-validacion.md`, `tests/test_debilidades_doc.py` | Covered |
| MANAGE 1 | Risks prioritized, treated and managed | Risk register with mitigation; on a failure the agent's specification is corrected first | `docs/registro-de-riesgos.en.md`, `docs/cambios-validacion.md` | Covered |
| MANAGE 2 | Strategies to maximize benefits and minimize impacts, including deactivation | Stopping or discarding a chain; limits on turns and on consecutive failures; gate before Sprint Planning | `equipo detener`, `equipo cadena`, `ceremonias/cadena.yaml`, `ceremonia/compuerta.py` | Covered |
| MANAGE 3 | Third-party risks and benefits managed | Provider interchangeable in `.env`; data policy with its terms | `agente/proveedores.py`, `docs/datos-y-retiro.en.md` | Covered |
| MANAGE 4 | Monitoring, continual improvement and incident communication | Log per agent, minutes, resumption of chains; incident procedure. Continual improvement with the retrospective of the preparation: the team proposes, the person approves or discards and applies the change by hand (in the three real runs the team proposed zero changes, one based on a false alarm of a metric and one based on real signals but with the evidence wrongly attributed). No users to communicate to and no monitoring in production | `agente/registro.py`, `SECURITY.md`, `ceremonias/retrospectiva.yaml`, `equipo propuestas`, `tests/test_propuestas_comando.py` | Partial |

## EU AI Act: construction requirements

The requirements the regulation sets for high-risk systems are taken here as a design yardstick,
without claiming that this system is one.

| Article | What it asks (summary) | Project practice | Evidence | Status |
|---|---|---|---|---|
| Art. 4 | AI literacy of whoever operates the system | Step-by-step guide and the section "What whoever operates it needs to know" | `docs/guia-paso-a-paso.en.html`, `docs/ficha-del-sistema.en.md` | Covered |
| Art. 5 | Prohibited practices | Out-of-scope uses declared, including the article 5 practices | `docs/ficha-del-sistema.en.md` | Covered |
| Art. 9 | Risk management system | Risk register and a cycle of measured corrections | `docs/registro-de-riesgos.en.md`, `docs/cambios-validacion.md` | Covered |
| Art. 10 | Data and data governance | Invented data only, clean room, data policy | `docs/datos-y-retiro.en.md`, `tests/test_sala_limpia.py` | Covered |
| Art. 11 | Technical documentation | System card, design, specs and validation report | `docs/ficha-del-sistema.en.md`, `docs/diseno.md`, `specs` | Covered |
| Art. 12 | Automatic recording of events | Minutes, board history with each entry chained with a hash, and a log per agent; verification detects alterations, it does not prevent them | `ceremonia/acta.py`, `agente/registro.py`, `tablero/integridad.py`, `ceremonia/huellas.py`, `tests/test_integridad_historial.py` | Covered |
| Art. 13 | Transparency and instructions for use | Instructions for use, accuracy and limits in the system card | `docs/ficha-del-sistema.en.md`, `README.en.md` | Covered |
| Art. 14 | Human oversight | Human in the lead; stop and discard; gate; human approval before Sprint Planning, on by default | `docs/diseno.md`, `equipo detener`, `ceremonias/cadena.yaml`, `ceremonia/compuerta.py`, `tests/test_aprobacion_cadena.py` | Covered |
| Art. 15 | Accuracy, robustness and cybersecurity | Comparable metrics and runs; per-role permissions; each agent's identity checked with a key per start; check of the chain's result; test with a malicious Feature; CI | `validacion/metricas.py`, `tablero/reglas.py`, `tablero/claves.py`, `ceremonia/observaciones.py`, `tests/test_identidad.py`, `tests/test_entrada_maliciosa.py` | Covered |
| Art. 17 | Quality management system | Spec-Driven Development with Spec Kit, versioned constitution and CI | `.specify/memory/constitution.md`, `.github/workflows/ci.yml` | Covered |
| Art. 50 | Transparency of generated content | Each minutes file and each chain summary begins with a mark of AI-generated content, with the provider and the model; what each agent writes on the board is attributed to it in the history (stories do not carry a mark of their own) | `ceremonia/acta.py`, `ceremonia/acta_cadena.py`, `tests/test_acta.py`, `tests/test_acta_cadena.py` | Covered |

## Planned work

No work is planned for this local implementation: the four gaps it had (identity per agent, chained
history, silent failure and human approval, and malicious input with the generated-content mark)
were closed in specs 008 and 009, and each cites its evidence in the rows above.

What remains Partial or Gap is not resolved locally and belongs to the enterprise version:
GOVERN 1.1 (legal review of a specific use), GOVERN 5 (outside stakeholders, planned for the second
kit), MAP 3 (external benchmark), MEASURE 2.5 (validating with more runs and more models, which
depends on the quota and on outside providers) and MANAGE 4 (monitoring in production, with no
users or deployment). Also left for that version are digital signatures or external storage of the
history (hash chaining detects alterations, it does not prevent them) and an input filter.

## Sources

- NIST AI RMF 1.0 (NIST AI 100-1): https://doi.org/10.6028/NIST.AI.100-1
- NIST AI 600-1, generative AI profile: https://doi.org/10.6028/NIST.AI.600-1
- EU AI Act, text and articles: https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26
- The current EU AI Act calendar was set by the Digital Omnibus on AI, in force since 27/7/2026.
  Confirm dates and scope in EUR-Lex before citing them.
