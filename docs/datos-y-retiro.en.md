# Data and system retirement

Version 1.0, 24/12/2026. What data this implementation uses, where it goes, how long it is kept and
how the system is retired.

## What data goes in

- The Feature and the technical requirements the person loads (`experimento/`).
- The instructions and knowledge of each role (`roles/`).
- What the agents write on the board during the ceremonies.

This is invented test data. No real personal data and no data from clients or employers is used
(principle VIII of the constitution).

## Where it goes

Each agent turn sends the model provider chosen in `.env` its instructions, the ceremony context
and what it read from the board. With `falso` (the fake provider) and `ollama`, nothing leaves the
computer. With `compatible` or `claude`, the data travels to the provider and is subject to its
terms: a free plan may use prompts to improve its product. So, with any data that is not invented,
use `ollama`.

## What is kept and where

| What | Where | For how long |
|---|---|---|
| Board (stories, sprints, history) | `datos/tablero.db`, copies in `datos/copias/` | Until the person deletes it |
| Minutes of ceremonies and chains | `actas/` | Until the person deletes them |
| Log of each agent | `logs/` | Until the person deletes them |
| API keys | `.env` | Until the person deletes them |
| A2A key of the current start | `datos/clave-a2a` | While the team is up: the launcher deletes it on stop (after a forced shutdown, delete it by hand or the next start replaces it) |

None of these is versioned in git, except the validation minutes published in `actas/`: the seven
chains of the README showcase, each with its `backlog.md` (the backlog rebuilt from the minutes,
without using the model), and `actas/LEEME.md`. The rest of `actas/` is in `.gitignore`.
Logs and minutes contain no secrets. There is no automatic deletion: the person decides retention.

## How to retire the system

1. Stop the team: `uv run python -m equipo detener`.
2. Delete the local data: the `datos/`, `actas/` and `logs/` folders.
3. Delete `.env` and revoke the key in the provider's panel.
4. Delete the project folder.

After that, nothing of the system remains on the computer. What was already sent to a provider
stays subject to its terms.
