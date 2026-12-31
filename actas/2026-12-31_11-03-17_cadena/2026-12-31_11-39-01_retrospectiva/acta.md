> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: retrospectiva — 2026-12-31_11-39-01_retrospectiva

## Datos de la corrida

- **Ceremonia**: retrospectiva
- **Objetivo**: Revisar cómo trabajó el equipo al preparar el sprint: qué salió bien, qué no y qué cambiaría en su forma de trabajar.
- **Inicio**: 2026-12-31T11:39:01-03:00
- **Fin**: 2026-12-31T11:40:25-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 22 turnos por ceremonia; vueltas por discusión (Qué cambiaríamos: 1)
- **Turnos usados**: 20 de 22
- **Cómo terminó**: completa
- **Cadena**: 2026-12-31_11-03-17_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Propuestas

Las decide la persona, con `uv run python -m equipo propuestas ver <id_cadena>`: nada se cambia solo.

### P1 — pendiente

- **Problema**: Se registraron múltiples riesgos y dependencias duplicados entre el Backlog Refinement y el Sprint Planning debido a la falta de coordinación.
- **Evidencia principal**: M4b·par2
- **Evidencia**: M4b (métrica «Pares candidatos a duplicado»: 8); E3 (eslabón 3 de la cadena, Backlog Refinement #1: acta 2026-12-31_11-04-40_refinement/acta.md); E7 (eslabón 7 de la cadena, Sprint Planning: acta 2026-12-31_11-37-41_planning/acta.md)
- **Cambio**: Agregar instrucción de verificar los riesgos y dependencias ya registrados en el Refinement antes de crear nuevos registros en el Planning.
- **Archivo**: roles/dev/instrucciones.md, sección «Tus responsabilidades»
- **Dueño**: dev
- **Marcas**: no válida (evidencia no coincide: M4b·par2 no tiene turnos ni registros de dev)

## Decisiones y pendiente

Decisiones:
- El equipo destacó como positivo el cumplimiento de la compuerta de Ready (100 %) y la estimación precisa en el Sprint Planning (M3, M6).
- Se propuso ajustar las instrucciones del Dev Team para evitar duplicar registros de riesgos y dependencias entre el Refinement y el Planning (M4b).

Pendiente:
- Revisar y formalizar la propuesta P1 para optimizar el registro de riesgos y dependencias en futuras ceremonias.

## Conversación

### Paso 1 — Qué salió bien

_completo_

**#1 Scrum Master**: Excelente planificación y cumplimiento de la compuerta en S-1 (100 % en Ready), con un flujo ágil y transparente en todo el equipo.

**#2 Product Owner**: Funcionó muy bien la colaboración del equipo para lograr una estimación precisa y cumplir con el 100% de las stories candidatas listas en Ready (M2, M3), permitiendo un Sprint Planning fluido y exitoso donde comprometimos todo el alcance planificado para el Sprint 1.

**#3 Dev Ana**: Funcionó muy bien la estimación y el alineamiento en el Refinement, logrando que el 100% de las stories candidatas cumplieran el DoR y entraran al Sprint 1 (M3, M6).

**#4 Dev Bruno**: Funcionó muy bien la estimación y la revisión técnica colaborativa en el refinement y el planning, logrando que el 100 % de las stories llegaran a Ready y fueran comprometidas al Sprint 1 sin desbordar la capacity. M6.

**#5 Quality Engineer**: Como QE, funcionó muy bien el cumplimiento riguroso del DoR y la validación temprana de los criterios de aceptación en el refinement (M3 = 1.00), lo que permitió llegar al Sprint Planning con todas las stories candidatas listas (100% compuerta) y evitar retrabajos de calidad.

**#6 Tech Architect**: Funcionó muy bien el trabajo colaborativo en el refinamiento y la planificación, logrando cumplir el 100 % de la compuerta y comprometer todas las stories al Sprint 1 con una clara visión técnica (M3b.a, M3b.b, M3b.c).

### Paso 2 — Qué no salió bien

_completo_

**#7 Scrum Master**: M7 (Fundamentos sin cerrar: 1) muestra que quedó una pregunta abierta técnica sin resolver en los fundamentos (TA), lo que afecta la transparencia temprana.

**#8 Product Owner**: No salió bien que tuvimos duplicidad de registros en los riesgos y dependencias (M4b con 8 pares candidatos a duplicado), lo que indica que debemos coordinar mejor para no registrar información redundante en el Backlog Refinement y el Sprint Planning.

**#9 Dev Ana**: No salió bien que se registraron duplicados en los riesgos y dependencias (M4b con 8 pares candidatos), duplicando esfuerzos entre el Refinement y el Planning.

**#10 Dev Bruno**: No salió bien la generación de múltiples registros duplicados (M4b, con 8 pares detectados), especialmente en riesgos técnicos y dependencias sobre la base de datos y la integración entre US-1 y US-3 durante el Refinement y el Sprint Planning.

**#11 Quality Engineer**: Como QE, no salió bien que generamos múltiples registros de riesgos y dependencias duplicados (M4b = 8 pares candidatos a duplicado), reflejando falta de sincronización en el Dev Team durante el refinement y el planning.

**#12 Tech Architect**: No salió bien la generación de duplicados en los registros técnicos (M4b), donde se acumularon 8 pares candidatos a duplicado entre el refinamiento y el planning (como R-1, R-2 y R-14), lo que muestra falta de coordinación al registrar riesgos y dependencias.

### Paso 3 — Qué cambiaríamos

_terminó por su límite de vueltas_

**#13 Scrum Master**: Propondría ajustar las instrucciones del Dev Team para unificar la identificación de riesgos técnicos y dependencias en el Refinement, evitando así los duplicados registrados en el Planning (M4b).

**#14 Product Owner**: _(pasó)_

**#15 Dev Ana**: Propondría actualizar `roles/dev/instrucciones.md` para indicar que los riesgos y dependencias identificados en el Refinement no deben volver a registrarse en el Planning salvo que surjan cambios.

**#16 Dev Bruno**: _(pasó)_

**#17 Quality Engineer**: Propondría actualizar `roles/qe/instrucciones.md` para clarificar que los riesgos y dependencias registrados durante el Refinement deben revisarse y actualizarse en lugar de duplicarse en el Sprint Planning (M4b).

**#18 Tech Architect**: Propondría actualizar `roles/ta/instrucciones.md` para explicitar que el Tech Architect debe revisar los registros existentes antes de crear nuevos riesgos y dependencias en el Sprint Planning, evitando así los duplicados reflejados en M4b.

### Paso 4 — Acciones

_completo_

**#19 Scrum Master**: Propuesta:
Problema: Se registraron múltiples riesgos y dependencias duplicados entre el Backlog Refinement y el Sprint Planning debido a la falta de coordinación.
Evidencia principal: M4b·par2
Evidencia: M4b, E3, E7
Cambio: Agregar instrucción de verificar los riesgos y dependencias ya registrados en el Refinement antes de crear nuevos registros en el Planning.
Archivo: roles/dev/instrucciones.md
Sección: Tus responsabilidades
Dueño: dev

### Paso 5 — Cierre

_completo_

**#20 Scrum Master**: Decisiones:
- El equipo destacó como positivo el cumplimiento de la compuerta de Ready (100 %) y la estimación precisa en el Sprint Planning (M3, M6).
- Se propuso ajustar las instrucciones del Dev Team para evitar duplicar registros de riesgos y dependencias entre el Refinement y el Planning (M4b).

Pendiente:
- Revisar y formalizar la propuesta P1 para optimizar el registro de riesgos y dependencias en futuras ceremonias.

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
