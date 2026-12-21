# Contrato: acta de la cadena

## Carpeta

```text
actas/<AAAA-MM-DD_HH-MM-SS>_cadena/
├── cadena.json             # estado y resumen estructurado (data-model.md §4)
├── resumen.md              # armado desde cadena.json
├── requerimientos.md       # copia de la entrada
├── fundamentos.md          # documento del TA (si se produjo)
├── <AAAA-MM-DD_HH-MM-SS>_fundamentos/      # acta de la spec 003 (acta.json, acta.md, fundamentos.md)
├── <AAAA-MM-DD_HH-MM-SS>_story-writing/
├── …                                       # una por corrida, también las interrumpidas
└── <AAAA-MM-DD_HH-MM-SS>_planning/
```

Todo en UTF-8, en español, con el enmascarado de secretos del registro de la spec 002. Escritura
atómica con reintentos (spec 003). Se reescribe al cambiar el eslabón en curso, al terminar cada
eslabón y al cerrar un tramo.

## `acta.json` de cada eslabón

El de la spec 003 (versión 1) con los campos opcionales nuevos de data-model.md §3: `cadena`,
`vuelta`, `contexto_recortado`, `documento`, `compuerta`, `sprint`, `rechazos_motor`, y en cada
resultado `prioridad` y `motivo_dropped`. `acta.md` suma, cuando corresponden, las secciones
"Compuerta", "Sprint" (goal, capacity, comprometido, stories, tomas aceptadas y rechazadas,
incumplimientos) y "Documento" (enlace al archivo o "no se produjo").

## `resumen.md`

```markdown
# Cadena: 2026-12-07_10-00-00_cadena

## Datos
- **Estado**: terminada | cortada en el eslabón 3 (motivo) | en curso | descartada
- **Features**: F-1 — <título> (prioridad 2-High)
- **Requerimientos técnicos**: requerimientos-tecnicos.md (copia en requerimientos.md)
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite  [⚠ distinto entre tramos: …]
- **Parámetros**: 6 stories nuevas; 4 por Refinement; capacity 24 (4 × 8, reserva 25 %); umbral 90 %

## Eslabones
| # | Ceremonia | Cómo terminó | Acta |
| --- | --- | --- | --- |
| 0 | Fundamentos técnicos | completa | 2026-12-07_10-00-01_fundamentos/acta.md |
| 3 | Backlog Refinement #1 | interrumpida → completa al continuar | … |

## Evolución del backlog
| Después de | Draft | Prioritized | Refining | Ready | Committed | Dropped | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Story Writing #1 | 6 | 0 | 0 | 0 | 0 | 0 | 6 |

## Compuerta
4 de 5 candidatas en Ready (80 %): no se cumplió (umbral: más del 90 %).
Faltaba: US-5 — <título> (Refining; criterios 5 y 8).

## Sprint
S-1 "Sprint 1", 2026-12-07 a 2026-12-20. Goal: <goal>. Capacity 24, comprometido 21.
| Story | Título | Story points | Excepción DoR |
| --- | --- | --- | --- |
[Incumplimientos: …]

## Pendiente
- US-5 — <título>: Refining; faltan los criterios del DoR 5 y 8.

## Tramos
| # | Inicio | Fin | Motivo | Proveedor y modelo | Eslabones |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 10:00 | 2026-12-07 13:40 | el modelo dejó de responder (posible límite de uso del proveedor) | compatible, gemini-3.5-flash-lite | 0–3 |
| 2 | 2026-12-08 09:00 | 2026-12-08 11:15 | terminada | compatible, gemini-3.5-flash-lite | 3–7 |
```

Columnas de "Evolución del backlog": los estados del tablero con al menos una story en algún
eslabón, en el orden de `ESTADOS`, más Total. Los números salen de `ver_resumen` al terminar cada
eslabón (FR-036).
