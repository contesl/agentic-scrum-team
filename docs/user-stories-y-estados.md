# Formato de User Story y estados (complementa `docs/diseno.md`)

Fecha: 2026-11-13 (v5). Diseño propio basado en prácticas Scrum habituales.

## Reglas clave
1. **Campos requeridos:** **Title, State, Description, Acceptance Criteria.** Una story en **Draft** tiene solo esos campos. El resto (Assigned To, Story Points, Priority, Risk, Value area) se completa después.
2. **A la Refinement solo entran stories en estado Prioritized.**
3. **Refining = todavía no pasó el DoR.** Se espera que lo pase **durante la ceremonia** de Refinement.
4. **Ready = acuerdo del equipo en la ceremonia de Refinement**. No lo decide el PO solo.
5. "**Pull system, not Push system**" : el equipo toma trabajo de lo que está Ready; el PO no empuja.
6. Las stories que quedan **Refining** tras la Refinement #1 **entran directo a la Refinement #2** (no vuelven a Prioritized).
7. **Idioma: español**, con la misma estructura (Como/quiero/para; Dado/Cuando/Entonces).
8. **Flujo de ejecución:** **Committed** significa "comprometida en el sprint" (se mueve en la Planning) y después se recorre el ciclo detallado Building → To Test → Testing → Verified → Done.
9. **El Development Team incluye a los perfiles de calidad (QE)**, no solo a los Devs. Donde se dice "Dev Team" (p. ej. verificar el DoR o las transiciones de testing) se incluye al QE. Los roles de ejecución (Developer, Quality Engineer, Tech Architect) comparten la responsabilidad sobre la calidad; no hay un rol QA separado. Para el MVP, el Dev Team = Developers + Quality Engineer + Tech Architect. El Business Analyst se descarta (lo absorbe el PO); el SM facilita.

## Formato de User Story

### Descripción — requerido
`As a <user role>, I want <activity>, so that <business value>` → **Como <rol>, quiero <actividad>, para <valor de negocio>** (+ información adicional útil).
- WHO — rol (persona, dispositivo o sistema; idealmente una persona definida). WHAT — actividad. WHY — valor de negocio.
- Debe cumplir **INVEST**: Independent, Negotiable, Valuable, Estimable, Small, Testable.

### Acceptance Criteria — requerido
- Escenarios con título y **Dado / Cuando / Entonces** (Given / When / Then).
- En términos de negocio, entendibles por no técnicos; describen **el resultado, no instrucciones técnicas**; dicen qué necesita el PO para aceptar.

### Title — requerido. State — requerido (arranca en Draft).

### Campos no requeridos al crear → cuándo se completan
| Campo | Valores | Cuándo / quién |
|---|---|---|
| Priority | 1-Critical … 5-Very Low (default 3) | Prioritization · PO |
| Value area / Work Item Type | Business / Enabler | Story Writing · PO |
| Is this sensitive information? | Sí/No | Story Writing · PO (+TA) |
| Story Points | Fibonacci | Refinement · Dev Team (planning poker, incluye QE) |
| Risk | 1-High, 2-Medium, 3-Low | Refinement · Dev Team |
| Iteration (Sprint) | sprint | Sprint Planning |
| Assigned To | miembro | Al tomarla (Dev en Building, QE en Testing) — pull |
| Blocked | marca, no estado | Durante el sprint (fuera del MVP) |
| Parent (Feature) | Feature | Story Writing |
Fuera del alcance: campos administrativos de clasificación y fechas de release.

## Ciclo de vida de la User Story
| # | Transición | Quién | Cuándo / condición |
|---|---|---|---|
| 1 | → **Draft** | PO | Story Writing: solo campos requeridos; tiene sentido respecto de la Feature |
| 2 | Draft → **Prioritized** | PO | Prioritization: alineada a objetivos y Feature; contribuye a la hipótesis de beneficio |
| 3 | Prioritized → **Refining** | PO | Al empezar la Refinement; todavía no cumple el DoR |
| 4 | Refining → **Ready** | SM + Dev Team (Devs + QE), por acuerdo en la ceremonia | DoR verificado |
| 5 | Ready → **Committed** | Dev Team, en la **Sprint Planning** | Entra al Sprint Backlog (comprometida) |
| 6 | Committed → **Building** | Dev que la toma | Empieza el desarrollo |
| 7 | Building → **To Test** | Dev | Desarrollo terminado + tests unitarios pasados; queda para que la tome QE |
| 8 | To Test → **Testing** | QE que la toma | Empieza el testing |
| 9 | Testing → **Verified** | QE | Pasó el testing (si falla → vuelve a Building) |
| 10 | Verified → **Done** | **PO** | Verifica y la da por cumplida teniendo en cuenta el **DoD** |
| — | → **Dropped** | PO | Ya no es valiosa |
| — | **Blocked** | — | Check-box, no estado |
Las transiciones 6–9 son del Dev Team (incluye al QE); el perfil que mueve cada una se precisa en la tabla. **Committed** significa "comprometida en el sprint, sin empezar".

## Cómo juegan los estados en la cadena del MVP
| Paso | Qué pasa | Quién |
|---|---|---|
| Story Writing #1 | Crea stories en **Draft** con Title + Description + AC (+ Business/Enabler, Sensitive, Parent) | PO (+TA, QE) |
| Prioritization #1 | **Draft → Prioritized** las que se alinean a la Feature; fija Priority; **→ Dropped** las que no aportan | PO |
| Backlog Refinement #1 | Solo entran **Prioritized**. Al iniciar: **Prioritized → Refining** (PO). Durante la ceremonia: el Dev Team (Devs + QE, con TA si hace falta) discute, estima (SP), fija Risk, divide, aclara AC con el PO, revisa los 10 criterios del DoR. Al cerrar cada story: si el equipo acuerda que cumple el DoR → **Ready**; si no → queda **Refining** con los criterios que fallan | PO conduce; SM + Dev Team acuerdan |
| Story Writing #2 / Prioritization #2 | El PO corrige las que quedaron Refining (según el acta) y escribe/aprueba nuevas | PO |
| Backlog Refinement #2 | Entran las nuevas **Prioritized** y las que siguen **Refining** | Igual que #1 |
| Compuerta | % de candidatas priorizadas en **Ready** > 90% | SM |
| Sprint Planning | El Dev Team **toma (pull)** stories Ready hasta la capacity → **Committed** + Iteration = sprint | Dev Team + PO |
| (fuera del MVP) Sprint | Building (Dev) → To Test (Dev) → Testing (QE) → Verified (QE) → Done (PO, DoD) | |
Nota de capacity: la regla de 8 SP por "miembro de ejecución" incluye al QE (es parte del Dev Team); PO y SM no cuentan.

## Workflow para Jira (spec 002)
Estados: Draft, Prioritized, Refining, Ready, Committed, Building, To Test, Testing, Verified, Done, Dropped. Marca Blocked (flag). Campos: Priority, Story Points, Risk, Business/Enabler, Sensitive.
