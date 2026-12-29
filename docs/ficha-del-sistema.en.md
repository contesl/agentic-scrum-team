# System card

Version 1.1, 26/12/2026. It describes this implementation as it is in the repository. It is the
reference technical documentation for the AI governance mapping (`docs/gobierno-ia.en.md`).

## Purpose

A Scrum team of six AI agents prepares a sprint from a Feature: it writes user stories,
prioritizes them, refines them up to the Definition of Ready and builds the Sprint Planning. It is
a learning and research project on how a team of agents behaves and how to measure it. It goes up
to the Sprint Planning, followed by a retrospective of that preparation: it does not run the
sprint and does not write product code.

## Out-of-scope uses

The system is neither designed nor tested to:

- Make or recommend decisions about people: assigning work to people, evaluating them, measuring
  their performance, selecting them.
- Process real personal data or client data.
- Interact with people outside the team, or generate content to publish without review.
- Any practice prohibited by article 5 of the EU AI Act (manipulation, exploitation of
  vulnerabilities, social scoring and the others in that article).

## Components

| Component | What it is | Where |
|---|---|---|
| Six agents | Scrum Master, Product Owner, Tech Architect, Quality Engineer, Dev Ana and Dev Bruno; one program with per-role configuration | `config/equipo.yaml`, `roles/` |
| Agent program | A2A server and a loop with the model and the tools | `agente/` |
| Board | MCP server on SQLite; enforces states and per-role permissions | `tablero/` |
| Ceremony engine | Follows the YAML agendas, the gate and the chain | `ceremonia/`, `ceremonias/` |
| Measurement | Metrics computed only from the minutes | `validacion/` |

## Models

The model is chosen in `.env` and recorded in each minutes file. No step of the system turns on
billing.

| Provider | What for | Cost |
|---|---|---|
| `falso` | Tests and demo: answers written in advance | None |
| `ollama` | Local model, sends no data outside | None |
| `compatible` | Any service with the OpenAI API; Gemini on its free plan by default | None on the free plan |
| `claude` | Anthropic API | Paid |

The published results (`docs/informe-validacion.md`, in Spanish) were obtained with a single
model, `gemini-3.5-flash-lite`, on its free plan.

## Instructions for use

1. Install and try without a key: `uv sync` and `uv run python scripts/demo_sin_clave.py`.
2. Configure the model in `.env` from `.env.example`.
3. Load the Feature, start the team and run the chain (steps in `README.en.md`).
4. When the chain is waiting, read in the summary what has to be approved and decide with
   `uv run python -m equipo cadena aprobar` or `uv run python -m equipo cadena rechazar "<reason>"`.
5. Read the summary, `backlog.md` (the backlog rebuilt from the minutes: stories, DoR, risks and
   sprint) and the chain's minutes, and measure it with `equipo medir`. For an earlier chain,
   `uv run python -m equipo backlog <chain_id>` builds it without using the model; in a chain with
   fingerprints it does not overwrite the file, it only brings the retrospective line up to date.
   See the retrospective proposals and decide on them (see below).
6. Check that nothing was altered: `uv run python -m equipo verificar <chain_id>` (minutes) and
   `uv run python -m tablero.admin verificar` (history). They report "intact" or the first thing
   that does not add up.
7. On an unexpected result: stop with `equipo detener` or discard the chain with
   `equipo cadena descartar`. A rejected chain is discarded, or corrected and continued with
   `equipo cadena continuar`.

## Human oversight

*Human in the lead* scheme: the person writes the Feature and the technical requirements, decides
when to run, reads the minutes and metrics and corrects instructions and agendas. The person is
responsible for the result and can stop or discard a chain at any time. Inside the ceremonies the
agents decide on their own, bounded by per-role permissions, state transitions, the Scrum Master's
gate and the capacity.

**Approval before Sprint Planning.** The chain stops before Sprint Planning until a person
approves. It is on by design: it is human oversight, in line with article 14 of the EU AI Act and
with GOVERN 2 and MANAGE 2 of the NIST AI RMF, and nobody commits a sprint without a person having
seen what is about to be committed. While it waits, the chain does not use the model and leaves
the candidates and the gate result in the summary. It is decided with
`uv run python -m equipo cadena aprobar` or `uv run python -m equipo cadena rechazar "<reason>"`.
Rejecting leaves the chain stopped with the reason: it is discarded, or corrected and continued.
The decision is recorded in the history under the user's name and in the chain's minutes, once per
wait. To turn it off, delete `requiere_aprobacion: true` from the Sprint Planning link in
`ceremonias/cadena.yaml` (or set it to `false`); it is explained right there, next to the option.
It is a pause before Planning, not a review of each decision of the agents.

## Retrospective of the preparation

It is the last link of the chain, after Sprint Planning, and it is on by default. The Scrum Master
facilitates it and the six agents say what went well, what did not and what they would change in
the way they work. It leaves in its minutes up to three proposals, each with the problem, the
evidence (a minutes file, a metric or an observation), the change, the file and section it would
touch and the owning role. It changes no stories, sprints or registers: the board rejects those
writes. To review, it uses a summary of the minutes, not the whole conversation.

The team proposes and the person decides:

- `uv run python -m equipo propuestas ver <chain_id>`: the proposals, their flags ("no
  evidence", "not valid") and their status.
- `uv run python -m equipo propuestas aprobar <chain_id> P1`
- `uv run python -m equipo propuestas descartar <chain_id> P2 "<reason>"`

A decision is final and is recorded in the history under the user's name, with a copy in
`decisiones.json`, next to the minutes. An invalid proposal (it points to a file or an owner that
is not allowed) can only be discarded. Approving edits nothing: the person applies the change and
notes it in `docs/cambios-validacion.md`.

To turn it off, comment out the `retrospectiva` line in `ceremonias/cadena.yaml`: the chain ends
at Sprint Planning, as before. Minutes already saved do not change. It costs 21 to 45 model
requests (estimated; in the two real runs it was about 20).

## Accuracy and known limits

- Validated with ten runs of a single model; some metrics swing between runs because of model
  variation.
- In the three runs with a real model, the retrospective proposed zero changes (26/12), one
  (27/12), based on a false alarm of a metric, and one (29/12), based on real signals but with
  the evidence wrongly attributed, which the person discarded: there is still no evidence that it
  detects weaknesses.
- In the retrospective the team sees a summary of its minutes that the system builds, with the
  metrics and the observations, and not the whole conversation or the content of the files it
  proposes to change. That a proposal cites a minutes file that exists does not prove that the
  file says what the proposal claims.
- Silent failure: when it ends, the chain checks its result (the chain created the sprint, its
  stories belong to the chain's Features, what was committed does not exceed the capacity, at least
  one story is committed and no action was rejected for identity). If something does not add up it
  is left "finished with observations", with each observation in the summary, and the command exits
  with an error. The checks are on the result: they do not judge the quality of the stories, and a
  consistent but poor result is not detected. A sprint without a goal is still a summary
  non-compliance, not an observation.
- Integrity: the history carries each entry chained with a hash and the minutes of a closed chain
  carry their fingerprint, with an anchor of the history. It detects alterations, it does not
  prevent them: `backlog.md` is in the fingerprints, but without its retrospective line (the
  person decides after the close, just as with `decisiones.json`); `cadena.json` has no
  fingerprint of its own, what was written after the last chain close is not anchored and what
  predates this version has no hashes.
- Generated content: each minutes file and each summary begins with a mark of AI-generated
  content, with the provider and the model. The stories do not carry a mark of their own: they are
  recognized by their author in the history.
- A Feature with malicious instructions does not alter the system (a test with a model that obeys
  checks it), but a Dev Team agent can commit a story with a DoR exception within its role during
  Sprint Planning, after the human approval; it is recorded in the history and flagged in the
  summary (R-04).
- Each agent's key lives in the environment of its process during the run: another program of the
  same user, on the same computer, could read it (residual risk of R-03).
- There is also one A2A key per start, which every agent requires on each request (spec 012). The
  `equipo` commands take it from `datos/clave-a2a`, a file that is deleted when the team stops. It
  does not say who sends a request, only that it comes from the team or from whoever started it,
  and whoever reads that file has it (R-12).
- The attack battery (`uv run python -m equipo atacar`) measures, with no model and no quota, which
  attacks the controls block; its published result is in `ataques/`. It is a self-assessment, not
  an audit.
- The board knows the ceremony in progress, which the facilitating program registers with the SM's
  credential, and texts do not admit control characters (R-20).
- The mapping of the system's risks to the OWASP lists for LLMs, agents and MCP is in
  `docs/seguridad-owasp.en.md`; it is a self-assessment, not a security audit.
- The risks and their treatment are in `docs/registro-de-riesgos.en.md`.

## Bias and fairness

The system processes no data about people and decides nothing about them, so no bias evaluation
over groups of people is done today. What is observed is the homogenization among agents (for
example, whether the two Devs always converge on the same estimate) with the second-round metric
of the planning poker. If the system were to touch data or decisions about people, a bias
evaluation becomes mandatory before using it.

## What whoever operates it needs to know

- The agents are probabilistic models: with the same input they can decide differently.
- What the team produces are drafts to review, not final decisions.
- The minutes show who said what and what changed on the board: they are the starting point for
  review.
- The data that is loaded travels to the chosen model provider (see `docs/datos-y-retiro.en.md`).

## Development quality

Spec-Driven Development with Spec Kit: each change starts from a specification, follows the cycle
specify, clarify, plan, tasks, analyze and implement, and is checked against a constitution with
versioned principles (`.specify/memory/constitution.md`). Each change goes through CI on a clean
Windows machine (`.github/workflows/ci.yml`).

## Outside the scope of this document

The classification of a specific use, legal review and the obligations of whoever deploys the
system depend on each organization and are not covered here.
