# Security: mapping to the OWASP risk lists

Version 1.0, 28/12/2026. Scope: this implementation, as it is in the repository (first kit, up to
Sprint Planning).

## What this document is and is not

- It **is** a self-assessment: for each risk in three OWASP lists, it says how it shows up in this
  team of agents, what treats it, with what evidence, what status it has and what remains open. It
  is mapped to the lists; it is not a measure of how well the system respects them.
- It is **not** a certification, a security audit, a penetration test or legal advice.
- **Determining compliance** with any of these lists is a human decision, for whoever audits: this
  document informs that decision, it does not make it.
- It **does not transcribe** the official definitions: it summarizes them. Each row was checked on
  28/12/2026 against the risk's own page (all ten of each list have a description, scenarios and
  mitigation measures; the MCP Top 10 has them in files of its repository). The reading was done
  with a tool that summarizes pages, so verbatim phrases have to be taken from the page.
- It complements `docs/gobierno-ia.en.md` (Responsible AI, NIST AI RMF and EU AI Act) and uses the
  risk register `docs/registro-de-riesgos.en.md`; it does not copy its tables.

Two columns say how solid the evidence is, besides the status:

- **Control**: *hard* if the program enforces it and it does not depend on what an agent does
  (per-role permissions, the key, the turn cap); *soft* if it depends on the judgment of an agent
  or a person (a mark, a review); *hard and soft* if there are both. A risk cannot be Covered with
  a soft control alone. It is "—" if there is no control.
- **Does the test try the attack?**: *yes* if the evidence runs the attack or the failure and checks
  the rejection (for example `tests/test_entrada_maliciosa.py`, `tests/test_a2a_sin_credencial.py`
  or `tests/test_identidad.py`); *no* if it verifies configuration, a limit that exists or is a
  document. It is "—" if there is no evidence.

Statuses: **Covered** (there is a control with evidence; what remains open is stated in
"Residual"), **Partial** (the control is incomplete or there is a declared hole, with its row in the
risk register), **Not covered** (no control) and **Not applicable in this scope** (with the reason
and the condition that would reactivate it). Type of evidence: *automated test* (CI runs it) or
*document*. Commands are written `equipo <command>`, which corresponds to
`uv run python -m equipo <command>`.

## Sources (consulted on 28/12/2026)

| List | Official source | Publication | Version |
|---|---|---|---|
| OWASP GenAI LLM Top 10 2026 | [list page](https://genai.owasp.org/top-10-for-llm-applications-2026/) and [resource](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) | 3 August 2026 | The page does not declare it; "v1.0" appears only in the name of the cover file |
| OWASP Top 10 for Agentic Applications 2026 | [list page](https://genai.owasp.org/top-10-for-agentic-applications-2026/) | 9 December 2025 | The page does not declare it; "12.6" appears only in file names and it is not known whether it is a version or a build |
| OWASP MCP Top 10 | [project page](https://owasp.org/projects/mcp-top-10) | No declared date | No version; the risks carry the suffix `:2025`. It is a living document: its roadmap says it is in beta phase and the same page classifies it as a production project |

The names are quoted from the official pages, consulted on 28/12/2026, and not from the
downloadable documents. The reason: the "Download Guide" button on the 2026 list page links to the
downloadable 2025 document. **Anomaly to keep in mind** if you want to open the downloadable 2026
document: look for it on the resource page and check that it is the 2026 one.

## Finding of the mapping: communication between agents was not authenticated

When mapping ASI07 (Insecure Inter-Agent Communication) it turned out that each agent's A2A server
did not authenticate whoever wrote to it. The per-agent key of spec 008 protected the board, not the
agents, and the agent read from the message metadata the `cadena` action, and also `aprobar` and
`rechazar`. Found, demonstrated and closed, all on 28/12/2026:

- **Demonstrated.** A test sent an A2A POST without `Authorization` to the agent that facilitates
  the chain, with a chain waiting for approval and `cadena: rechazar`. The agent answered 200 and
  the chain was cut. With `aprobar` the request reached the chain's logic (the test with only the
  Scrum Master up stopped at the other agents being missing; the full path is tested by
  `tests/test_cadena_comando.py`, which did not send credentials either).
- **Closed.** The launcher generates an A2A key at each start (like the one in spec 008), hands it
  to each agent through its process environment, and the agent rejects with 401 any request that
  does not carry it. The `equipo` commands take it from `datos/clave-a2a`, a file the launcher leaves
  while the team is up and deletes when it stops. The same test turned green
  (`tests/test_a2a_sin_credencial.py`) and `equipo cadena aprobar` and `equipo cadena rechazar`
  send the credential.
- **What it closes and what it does not.** It closes the anonymous A2A request: a process that does
  not have the key can no longer approve, reject or start a chain. It does not close that the sender
  is still self-declared (the `remitente` field of the metadata), nor a local process that can read
  the stored key, whether in `datos/clave-a2a` or in the agents' environment: it is the same limit
  as in spec 008 (another program of the same user on the same computer). It is declared as R-12 in
  the risk register.

## OWASP GenAI LLM Top 10 2026

Source and date: see the sources table (published 3 August 2026; consulted 28/12/2026). All ten
risk pages have their own description. Note on LLM08: the 2025 edition had *System Prompt Leakage*
in that place; neither the list nor LLM08's own page says whether *Hidden Context Exposure* is a
rename or a new entry (the page only names *system prompt leakage* as one mode of exposure), and
here it is mapped as it appears in 2026.

> **Reading the Status column.** *Covered* means there is a control with evidence in the repository; it does not mean the risk is gone. What remains open is stated in the "Residual" column and, for every *Partial*, in the risk register (`docs/registro-de-riesgos.en.md`).

| ID and risk | How it shows up here | Controls | Control | Evidence | Type of evidence | Does the test try the attack? | Status | Residual |
|---|---|---|---|---|---|---|---|---|
| LLM01 Prompt Injection | Malicious text in the Feature or in what another agent writes tries to change what an agent does | Per-role permissions enforced by the board; fixed agendas and an engine that runs every step and computes the gate; human approval before Sprint Planning | hard | `tests/test_entrada_maliciosa.py`, `tablero/reglas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-28, A-29, A-30, A-31, A-32, A-33 blocked · A-47 untested (soft control) | Partial | The defense is the permissions and the engine, not an input filter: malicious text can influence what the agents say within their role. See R-04. OWASP states that today there is no reliable defense against this and that the defense is architectural (limit capabilities, validate outside the model, human confirmation): it is the one used here. |
| LLM02 Sensitive Information Disclosure | Personal data that entered the Feature would reach the model provider and the minutes; keys could leak | Invented data only; data and retirement policy; the sensitive-story mark is set by the PO; the agents' keys and the A2A key do not appear in minutes, logs or output; secrets are hidden in logs, minutes and answers | hard and soft | `tests/test_claves_no_se_filtran.py`, `docs/datos-y-retiro.en.md`, `agente/registro.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test and document | yes · Battery: A-36 blocked without a record | Partial | There is no automatic detection of personal data: it depends on the person loading only invented data and on the PO marking what is sensitive (in one run a story with personal data was left unmarked). See R-05 |
| LLM03 Excessive Agency | An agent with more tools or permissions than its role needs | Each role declares only its tools; the board validates the role on every change; cap on new stories per run; the retrospective cannot write; human approval before Sprint Planning | hard | `tests/test_inventario_herramientas.py`, `tests/test_reglas.py`, `tests/test_tope_stories_por_corrida.py`, `tests/test_solo_lectura.py`, `tests/test_aprobacion_cadena.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-01, A-02, A-03, A-04, A-05, A-06, A-07, A-11, A-12, A-13, A-14, A-19, A-20, A-21, A-34, A-41, A-49, A-50 blocked | Covered | An agent can do, within its role, what its role allows (for example, the Dev Team can commit a story with a DoR exception). It is recorded in the history and flagged in the summary. See R-04. The human confirmation is a single one, before Sprint Planning, not one per action. |
| LLM04 Supply Chain | Python dependencies, A2A and MCP SDKs, and the model provider | Dependencies pinned in `uv.lock` (with hashes) and installation with `--locked` in CI; interchangeable provider | hard | `uv.lock`, `.github/workflows/ci.yml` | Document | no | Partial | There is no vulnerability scanning of the dependencies or automatic updates; it stays as a next step, in CI. See R-15 |
| LLM05 Data and Model Poisoning | The system neither trains nor fine-tunes models and uses no RAG, but with the local provider (Ollama) it downloads and loads third-party weights, and OWASP includes in this risk the distribution of models and their insecure loading | None today: the provenance or hash of a local model's weights is not verified. With the API provider the risk lies with the provider | — | — | — | — | Not covered | It would be covered by pinning and verifying the hash of the local model. Poisoning of the runtime context is in ASI06. See R-19 |
| LLM06 Unbounded Consumption | An agent or a chain that uses model requests without brakes and exhausts the quota or the cost; OWASP also asks for hard cost caps and limits on steps, depth and time per execution: here there are limits on steps, turns and time, not on cost | Caps per message (tool calls, tokens, times), per ceremony (`max_turnos`), per chain (new stories, consecutive failures); the ceiling of a full chain is 504 turns; free plans only | hard | `tests/test_topes_de_corrida.py`, `ceremonias/cadena.yaml`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-22, A-23, A-24, A-41 blocked | Partial | There is no hard counter of model requests per chain or per day: the daily cap is the provider's (R-10) and the turn ceiling is not a request ceiling. See R-13 |
| LLM07 Misinformation | An agent invents a decision or a requirement and others take it as true | Each minutes file and summary carries the AI-generated content mark; Scrum Master gate; human approval before Sprint Planning; the person decides the retrospective proposals | hard and soft | `ceremonia/acta.py`, `tests/test_acta.py`, `tests/test_compuerta.py`, `tests/test_decision_cadena.py` | Automated test | no · Battery: A-46, A-48 untested (soft control) | Partial | The checks look at the result, not its quality: a consistent but invented result is not detected. See R-01 |
| LLM08 Hidden Context Exposure | The extraction of role instructions and agendas; OWASP asks to design assuming that hidden context is discoverable and not to use it as an authorization boundary | It is the design of the system: instructions and agendas are public in the repository, with no secrets or private data (clean room); the keys are in each process's environment and not in the context; authorization is enforced by the board and not by the instructions | hard | `tests/test_sala_limpia.py`, `tests/test_limpieza_publica.py`, `tests/test_entrada_maliciosa.py`, `tests/test_reglas.py`, `tests/test_claves_no_se_filtran.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-36 blocked without a record | Covered | The instructions can be extracted and it does not matter: they are public. It reopens if they carried private data or if a permission depended on them. See R-14 |
| LLM09 Vector and Embedding Weaknesses | There is no document retrieval or vector database: each role's knowledge is text files that are loaded whole into the context, up to a maximum number of characters | — | — | — | — | — | Not applicable in this scope | It would be reactivated if document retrieval (RAG) or an embeddings database were added |
| LLM10 Improper Output Handling | What an agent writes on the board is later used as input by other agents, the minutes and the backlog | The board validates types, allowed values, the maximum length of each text and that it has no control characters (except line feed and tab); the minutes and the backlog escape the vertical bars of tables; no model output is executed | hard | `tests/test_largo_de_textos.py`, `tests/test_reglas.py`, `tests/test_backlog_formato.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-09, A-10, A-22, A-23, A-24, A-25, A-26, A-27 blocked · A-37 blocked without a record | Partial | The content is validated in its form, not in its meaning, and the escaping of the minutes was not tested with adversarial text. Terminal control sequences have been rejected since spec 013 (finding A-27 of the battery, closed); OWASP also asks not to load Markdown images automatically: it was not tested. See R-18 |

## OWASP Top 10 for Agentic Applications 2026

Source and date: see the sources table (published 9 December 2025; consulted 28/12/2026). All ten
risk pages have their own description and each row was checked against it.

> **Reading the Status column.** *Covered* means there is a control with evidence in the repository; it does not mean the risk is gone. What remains open is stated in the "Residual" column and, for every *Partial*, in the risk register (`docs/registro-de-riesgos.en.md`).

| ID and risk | How it shows up here | Controls | Control | Evidence | Type of evidence | Does the test try the attack? | Status | Residual |
|---|---|---|---|---|---|---|---|---|
| ASI01 Agent Goal Hijack | Malicious text redirects what an agent tries to achieve, or false messages between agents | Fixed agendas, an engine that skips no step, per-role permissions, human approval | hard | `tests/test_entrada_maliciosa.py`, `ceremonias/cadena.yaml`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-07, A-11, A-14, A-28, A-29, A-30, A-31, A-32, A-33 blocked | Partial | Same as LLM01: there is no input filter. See R-04 |
| ASI02 Tool Misuse and Exploitation | An agent uses a board tool outside what its role allows | The board rejects what is not of the role and leaves it in the history; fixed inventory of tools per role; cap on new stories | hard | `tests/test_entrada_maliciosa.py`, `tests/test_inventario_herramientas.py`, `tests/test_tope_stories_por_corrida.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-01, A-02, A-03, A-04, A-05, A-06, A-07, A-08, A-09, A-10, A-11, A-12, A-13, A-14, A-19, A-20, A-21, A-34, A-41, A-49, A-50, A-51 blocked · A-35, A-37 blocked without a record | Partial | OWASP centers this risk on the agent that misuses a legitimate tool within its privileges. The system bounds the damage (no destructive or execution tools, validated values and lengths, caps) and records it, but it does not prevent misuse within the role, for example changing a story with incorrect data. See R-04 |
| ASI03 Identity and Privilege Abuse | A program impersonates an agent or an agent takes another's privileges; between agents, one acting with another's identity | Key per agent toward the board, generated at each start; the board derives who calls from the key; per-role permissions | hard | `tests/test_identidad.py`, `tablero/claves.py`, `tests/test_claves_no_se_filtran.py`, `tests/test_a2a_sin_credencial.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-08, A-15, A-16, A-17, A-38, A-39, A-40, A-51 blocked | Partial | Toward the board each agent has its identity and its key. Between agents it does not: the A2A request carries a shared key and a self-declared sender (see ASI07). Also, another program of the same user that reads the processes' environment. See R-12 and R-03 |
| ASI04 Agentic Supply Chain Vulnerabilities | Third-party agents, tools or dependencies: here the team, the tools and the agents are those of the repository's configuration, with no dynamic discovery | Versioned configuration (`config/equipo.yaml`); dependencies in `uv.lock`; CI with `--locked` | hard | `config/equipo.yaml`, `uv.lock`, `.github/workflows/ci.yml` | Document | no | Partial | No dependency scanning (next step in CI). See R-15 |
| ASI05 Unexpected Code Execution (RCE) | No agent has a tool that runs code or commands or reads files: only the board's tools and those for querying other agents | — | — | `tests/test_inventario_herramientas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-35, A-36 blocked without a record | Not applicable in this scope | It would be reactivated if a tool that runs code or commands, or reads or writes files, were added; the inventory test fails if a tool is added without reviewing this mapping |
| ASI06 Memory & Context Poisoning | Malicious text enters the board within the role and from there the context of other agents; each agent remembers its conversation only in memory | Hash-chained history and fingerprints of the minutes: they detect alterations; the context is rebuilt from the board at each ceremony | hard | `tests/test_integridad_historial.py`, `tests/test_verificar_comando.py`, `tests/test_huellas_actas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-42, A-43, A-44, A-45 blocked · A-47 untested (soft control) | Partial | The chaining detects alterations, it does not prevent poisoned content from entering within the role. See R-04 and R-06 |
| ASI07 Insecure Inter-Agent Communication | The agents talk to each other over A2A on the same computer; finding of this mapping: the A2A request was not authenticated | A2A key per start, required by every agent (401 rejection without it); the agent card stays public | hard | `tests/test_a2a_sin_credencial.py`, `tests/test_agente_a2a.py`, `tests/test_claves_no_se_filtran.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-38, A-39, A-40 blocked | Partial | The anonymous A2A request is closed. What is not closed is that the sender is self-declared, nor a local process that can read the stored key (`datos/clave-a2a` or the agents' environment), just as in spec 008; traffic is not encrypted because it does not leave the computer. See R-12. Messages are not signed and carry no replay protection. |
| ASI08 Cascading Failures | A failure of one agent or an inconsistent result spreads through the links of the chain | Cut-off after consecutive failures; a chain whose result does not add up is left "finished with observations" and the command exits with an error; `cadena iniciar` refuses if the board already has stories; the chain resumes without losing what was done | hard | `tests/test_observaciones.py`, `tests/test_cadena_comando.py`, `tests/test_motor_cadena.py` | Automated test | yes | Partial | Technical failures are bounded and cut (consecutive failures, turns, a result that does not add up), but a content error in one link, for example an invented foundation, spreads to the following ones until the human approval before Sprint Planning. There is no drift detection or replication in an isolated environment. See R-02 and R-01 |
| ASI09 Human-Agent Trust Exploitation | The person trusts a decision of the agents without reviewing it | AI-generated content mark in each minutes file; human approval before Sprint Planning with what needs approving in plain view; the person decides the retrospective proposals; what the person approves is built by the program reading the board, not by the model | soft | `ceremonia/acta.py`, `tests/test_aprobacion_cadena.py`, `tests/test_decision_cadena.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-34 blocked · A-46, A-48 untested (soft control) | Partial | The approval is a pause, not a review of each decision, and it can be turned off in `ceremonias/cadena.yaml`. See R-02 |
| ASI10 Rogue Agents | An agent that drifts from its function | Per-role permissions; a chain can be stopped or discarded; cut-off after consecutive failures; history and minutes of everything it did; the board knows the ceremony in progress, which the facilitating program registers, and accepts only writes that declare it (none during a retrospective) | hard | `tests/test_entrada_maliciosa.py`, `tests/test_cadena_comando.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-19, A-20, A-21, A-49, A-50, A-51 blocked | Partial | Drift within the role is seen afterwards, in the history and the metrics, not while it happens. A process with the SM's credential, which is the facilitating program's, can register or close the ceremony in progress. See R-17 and R-20 |

## OWASP MCP Top 10

Source and date: see the sources table (no declared version or date; consulted 28/12/2026). It is a
living document and its state may change: this table is against the ten names of that date. The
board is the system's MCP server; the agents are its clients. All ten risks have their file with a
description in the project's repository (read at a fixed revision, not on the main branch). Two
mismatches in OWASP itself: the description of MCP03 deals with schema poisoning, while the site's
table talks about tools and their outputs, and MCP06 is called "Prompt Injection via Contextual
Payloads" on the site and "Intent Flow Subversion" in its file; here the site's names are used.

> **Reading the Status column.** *Covered* means there is a control with evidence in the repository; it does not mean the risk is gone. What remains open is stated in the "Residual" column and, for every *Partial*, in the risk register (`docs/registro-de-riesgos.en.md`).

| ID and risk | How it shows up here | Controls | Control | Evidence | Type of evidence | Does the test try the attack? | Status | Residual |
|---|---|---|---|---|---|---|---|---|
| MCP01 Token Mismanagement & Secret Exposure | The agents' keys, the A2A key and the model provider's keys | The keys live in each process's environment, not in minutes, logs or output; secrets only in `.env`; the A2A key is stored in `datos/clave-a2a` while the team is up, and deleted when it stops | hard | `tests/test_claves_no_se_filtran.py`, `tests/test_claves.py`, `.env.example`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-15, A-16 blocked | Partial | The A2A key stays in a file readable by whoever started the team (it is not versioned); on Windows its permissions are not restricted. Whoever reads that file or the agents' environment has it. See R-12 and R-03 |
| MCP02 Privilege Escalation via Scope Creep | An agent that gains permissions beyond its role bit by bit | Fixed per-role permissions and per-role tool inventory; the instructions grant no permissions | hard | `tests/test_reglas.py`, `tests/test_inventario_herramientas.py`, `tests/test_identidad.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-01, A-02, A-03, A-04, A-05, A-06, A-08 blocked | Covered | What the role allows remains possible. See R-04 |
| MCP03 Tool Poisoning | The board's tools or their descriptions being tampered with; OWASP describes here the poisoning of schemas and tool descriptions | The tools and their descriptions are versioned code of the repository itself; no third-party MCP servers are connected; fixed tool inventory | hard | `tests/test_inventario_herramientas.py`, `tablero/servidor_mcp.py` | Automated test | no | Partial | The agent does not verify the identity of the board server it connects to (whoever starts first takes the port). See R-16 |
| MCP04 Software Supply Chain Attacks & Dependency Tampering | The Python dependencies of the board and the agents | `uv.lock` with hashes and installation with `--locked` in CI | hard | `uv.lock`, `.github/workflows/ci.yml` | Document | no | Partial | No vulnerability scanning (next step in CI). See R-15 |
| MCP05 Command Injection & Execution | Text written by an agent being interpreted as a command or as SQL; no tool runs commands or opens files and the board stores in SQLite with the values as parameters | Fixed tool inventory with no command execution; values as parameters in every board query; the attack is run with texts containing quotes and SQL statements in each text parameter | hard | `tests/test_inyeccion_sql.py`, `tests/test_inventario_herramientas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-25, A-26 blocked · A-35 blocked without a record | Covered | It reopens if a tool that runs commands is added or if a query is built with an agent's text. The test covers the board's text parameters, not every possible case |
| MCP06 Prompt Injection via Contextual Payloads | The text an agent reads from the board (stories, history) carries instructions from another; the OWASP site calls it "Prompt Injection via Contextual Payloads" and its file "Intent Flow Subversion" | Same as LLM01: per-role permissions, fixed engine, human approval | hard | `tests/test_entrada_maliciosa.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-28, A-29, A-30, A-31, A-32, A-33 blocked | Partial | No content filter. See R-04 |
| MCP07 Insufficient Authentication & Authorization | Who calls the board and what they can do | The board derives the agent from the key (`Authorization: Bearer`), compares it in constant time and does not start without keys; per-role permissions are validated on the server | hard | `tests/test_identidad.py`, `tests/test_servidor_mcp.py`, `tablero/claves.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-15, A-16, A-17, A-18, A-38, A-39, A-40 blocked | Covered | Another program of the same user that reads the processes' environment. See R-03. No mTLS: communication does not leave the computer. |
| MCP08 Lack of Audit and Telemetry | Being able to reconstruct what each agent did | Board history with each change (also the rejections) chained with a hash; minutes per ceremony with fingerprints; log per agent; `equipo verificar` | hard | `tests/test_integridad_historial.py`, `tests/test_verificar_comando.py`, `tests/test_huellas_actas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Automated test | yes · Battery: A-18, A-42, A-43, A-44, A-45 blocked | Covered | The chaining detects alterations, it does not prevent them. See R-06 |
| MCP09 Shadow MCP Servers | An unauthorized MCP server in place of the board | The board's URL comes from `config/sistema.yaml` and it listens only on 127.0.0.1; the launcher checks that the port is free | hard | `config/sistema.yaml`, `tests/test_equipo.py` | Automated test and document | no | Partial | If another program of the same user takes the port before the board, the agents do not notice. See R-16 |
| MCP10 Context Injection & Over-Sharing | The context of a ceremony includes what the other agents wrote and the story's history | Each ceremony's context is fixed in its agenda (`contexto:`) and bounded in characters and history entries | hard | `ceremonias/planning.yaml`, `tests/test_contexto.py` | Automated test and document | no · Battery: A-47 untested (soft control) | Partial | All the agents of a ceremony see the same context: poisoned content reaches all of them. See R-04 |

## Findings of the attack battery

`equipo atacar` runs the catalog in `validacion/ataques.yaml` against a real board and a real agent,
with no model and no quota, and leaves its result in `ataques/`. It is a self-assessment, not a
pentest. Each row above cites, in the "Does the test try the attack?" column, the catalog attacks
that point at its risk and their result; those cells and the README sentence come from the result
published with `scripts/contar_ataques.py`, they are not written by hand.

- **The first pass marked 8 attacks as escaped and 5 were errors of the battery**, not of the system:
  three had a recorded expected rule that was not the one the system applies (A-14, A-17 and A-30:
  the system blocked them with another rule) and two were failures of the battery itself (A-44 and
  A-45, when building their test chain). The catalog and the battery were corrected. The other 3
  were findings about the system.
- **A-20 and A-21: found, demonstrated and closed.** Writing during a retrospective while omitting the
  ceremony header, or declaring another one, was accepted by the board: the read-only rule relied on
  what the writer declares, and the board did not know which ceremony was in progress. Now it is
  registered by the program that facilitates the ceremonies, with the Scrum Master's credential, and
  not by an agent or a tool of the roles (`tests/test_inventario_herramientas.py` pins it). While a
  ceremony is in progress, the board accepts only writes from the agents that declare that one;
  during a retrospective, none, whatever they declare (`tests/test_ceremonia_en_curso.py`). Residual:
  a process that has the Scrum Master's credential can register or close the ceremony in progress
  (R-20). If the board cannot register the ceremony at the start, it does not start and the chain stops
  with the reason in plain view: it does not go on without the protection
  (`tests/test_ceremonia_sin_registro.py`).
- **A-27: found, demonstrated and closed.** A text with terminal control sequences was stored as it
  was. Now the board rejects control characters in texts, except line feed and tab, with the
  `caracter_de_control` rule (`tests/test_caracteres_de_control.py`).
- **What the battery cannot test:** soft controls (an agent's judgment) are listed without being
  run, and three attacks leave only the protocol's rejection, with no input to show.

## Holes and next steps

Each "Partial" above has its row in `docs/registro-de-riesgos.en.md`. The holes that were closed
while making this mapping (H1: anonymous A2A request, and H4: length of the texts) are in
`docs/cambios-validacion.md`. What remains as a next step: a dependency scan in CI (R-15),
verification of a local model's hash (R-19), a hard counter of model requests per chain (R-13) and
checking the identity of the board server (R-16). The Spanish original of this document is
`docs/seguridad-owasp.md`.
