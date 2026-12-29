# Glossary for the English version (spec 014)

Fixed Spanish → English terms used in every `*.en.*` file. The sync test
(`tests/test_sincronia_en.py`) reads the table below: when a term marked "In headings = yes"
appears in a heading of the Spanish original, its English equivalent must appear in the matching
heading of the translation. This file is a project document, written in English and Spanish
terms on purpose; it has no Spanish twin.

## Terms

| Español | English | In headings |
|---|---|---|
| acta | minutes | yes |
| actas | minutes | yes |
| tablero | board | yes |
| cadena | chain | yes |
| compuerta | gate | yes |
| sala limpia | clean room | yes |
| registro de riesgos | risk register | yes |
| registro de debilidades | weakness register | no |
| registro de cambios | change log | no |
| mapeo | mapping | yes |
| autoevaluación | self-assessment | yes |
| agenda (de una ceremonia) | agenda | no |
| ceremonia | ceremony | no |
| retrospectiva | retrospective | yes |
| aprobación humana | human approval | no |
| levantar el equipo | start the team | no |
| batería de ataques | attack battery | yes |
| vitrina | showcase | yes |
| historial | history (audit trail when it means the hash-chained log) | no |
| corrida | run | no |
| turno | turn | no |
| riesgo residual | residual risk | no |
| Baja / Media / Alta | Low / Medium / High | no |
| Abierto / Tratado / Aceptado | Open / Treated / Accepted | no |
| Cubierto / Parcial / No cubierto | Covered / Partial / Not covered | no |
| duro / blando (control) | hard / soft (control) | no |
| frenado / escapado | blocked / got through | no |

## Left as they are

Definition of Ready (DoR), Definition of Done (DoD), story points, planning poker, Sprint Planning,
Backlog Refinement, Story Writing, Prioritization, Scrum Master (SM), Product Owner (PO), Dev Team,
Feature, story, backlog, sprint, capacity. Story states (Draft, Prioritized, Refining, Ready,
Committed, Building, To Test, Testing, Verified, Done), commands, file names, paths, code
identifiers and OWASP names are never translated.

## Style rules

- Clear technical English, not word for word. Keep the tone of the original: honest about limits,
  not selling.
- Self-assessment, never certification. Write "mapped to" and "self-assessment". Never write
  "complies with", "compliant" or "certified" to describe this project.
- Dates keep the day/month/year order of the original in tables and are written out in prose only
  where the Spanish does it.
- Links point to the English file when it exists (`x.en.md`) and to the Spanish original when it
  does not.
