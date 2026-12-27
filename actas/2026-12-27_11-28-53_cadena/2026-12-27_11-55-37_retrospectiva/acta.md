> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: retrospectiva — 2026-12-27_11-55-37_retrospectiva

## Datos de la corrida

- **Ceremonia**: retrospectiva
- **Objetivo**: Revisar cómo trabajó el equipo al preparar el sprint: qué salió bien, qué no y qué cambiaría en su forma de trabajar.
- **Inicio**: 2026-12-27T11:55:37-03:00
- **Fin**: 2026-12-27T11:56:36-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 22 turnos por ceremonia; vueltas por discusión (Qué cambiaríamos: 1)
- **Turnos usados**: 20 de 22
- **Cómo terminó**: completa
- **Cadena**: 2026-12-27_11-28-53_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Propuestas

Las decide la persona, con `uv run python -m equipo propuestas ver <id_cadena>`: nada se cambia solo.

### P1 — pendiente

- **Problema**: Quedaron preguntas abiertas sin resolver en los fundamentos técnicos, afectando la métrica M7.
- **Evidencia**: M7 (métrica «Fundamentos sin cerrar»: 1); E0 (eslabón 0 de la cadena, Fundamentos técnicos: acta 2026-12-27_11-28-53_fundamentos/acta.md)
- **Cambio**: Agregar un control obligatorio en el cierre para verificar que todas las preguntas con dueño estén respondidas antes de avanzar.
- **Archivo**: ceremonias/fundamentos.yaml, sección «Cierre»
- **Dueño**: sm

## Decisiones y pendiente

Decisiones:
- Mantendremos la excelente colaboración y rigor en el Refinement y Sprint Planning que permitieron cumplir la compuerta con el 100 % de las stories en Ready y un S-1 sólido (E3, E7).
- Se propuso ajustar `ceremonias/fundamentos.yaml` para asegurar el cierre de preguntas abiertas.

Pendiente:
- Resolver las preguntas abiertas heredadas del PO para evitar impactar la métrica M7 en futuros ciclos.

## Conversación

### Paso 1 — Qué salió bien

_completo_

**#1 Scrum Master**: La colaboración del equipo funcionó muy bien para alcanzar el 100 % de las candidatas en Ready y cumplir con la compuerta en la Sprint Planning (E7), manteniendo una excelente transparencia y cero rechazos en las ceremonias.

**#2 Product Owner**: Destaco la excelente colaboración en el Backlog Refinement y el Sprint Planning (E3 y E7), logrando que el 100 % de las stories llegaran a Ready y estructurando un S-1 sólido acorde a la capacidad del equipo.

**#3 Dev Ana**: Gran trabajo en equipo durante el refinement y el sprint planning (E3 y E7); cumplimos con creces la compuerta de candidatas y logramos dejar el Sprint S-1 perfectamente configurado y listo para avanzar con solidez.

**#4 Dev Bruno**: Lo que funcionó muy bien fue la estimación conjunta y el rigor en la revisión de los criterios del DoR durante el Backlog Refinement (M3, M6), permitiendo que todas las stories llegaran a Ready sin fricciones y con el alcance técnico claro.

**#5 Quality Engineer**: Funcionó muy bien la rigurosidad en los criterios de aceptación y la validación conjunta del DoR (M2, M3), asegurando que las historias llegaran al Sprint Planning con casos de error y borde claros.

**#6 Tech Architect**: Destaco que logramos refinar y comprometer el 100% de las stories candidatas en el Sprint S-1 con un diseño técnico sólido y alineado, cumpliendo con la compuerta y las métricas de calidad.

### Paso 2 — Qué no salió bien

_completo_

**#7 Scrum Master**: M7 quedó en 1 debido a que quedaron fundamentos sin cerrar, evidenciando que debemos agilizar las definiciones técnicas en esa ceremonia.

**#8 Product Owner**: Quedó pendiente un fundamento sin cerrar (M7), lo que evidencia que debemos asegurar el cierre formal de los temas técnicos en esa ceremonia.

**#9 Dev Ana**: No salió bien que quedó un fundamento técnico sin cerrar (M7 = 1), lo que demuestra que debemos afinar las discusiones técnicas iniciales para no dejar cabos sueltos.

**#10 Dev Bruno**: En M7 tenemos 1 fundamento sin cerrar, lo que indica que quedaron algunos aspectos técnicos abiertos en la fase inicial que tuvimos que resolver sobre la marcha.

**#11 Quality Engineer**: M7 muestra que quedó un tema pendiente en los fundamentos técnicos sin cerrar.

**#12 Tech Architect**: M7 (Fundamentos sin cerrar) se mantiene en 1 debido a preguntas abiertas pendientes en los fundamentos técnicos, lo que demuestra que debemos acelerar la resolución de dudas con el PO antes del refinamiento.

### Paso 3 — Qué cambiaríamos

_terminó por su límite de vueltas_

**#13 Scrum Master**: Para mejorar M7, cambiaría las agendas o instrucciones de Fundamentos técnicos para incluir un control explícito que asegure resolver todas las preguntas abiertas antes de pasar a Story Writing.

**#14 Product Owner**: Para evitar que queden fundamentos sin cerrar (M7), propongo ajustar las instrucciones o la agenda de `ceremonias/fundamentos.yaml` exigiendo que todas las preguntas con dueño queden respondidas antes de avanzar a la siguiente ceremonia.

**#15 Dev Ana**: Para evitar que queden fundamentos sin cerrar (M7), sumaría una revisión explícita al final de la ceremonia de Fundamentos técnicos para validar que no queden preguntas con dueño pendientes.

**#16 Dev Bruno**: Para evitar que se repita M7, ajustaría las instrucciones de Fundamentos técnicos para exigir formalmente el cierre de todas las preguntas abiertas antes de dar por finalizada la ceremonia.

**#17 Quality Engineer**: Para solucionar M7, ajustaría las instrucciones de `ceremonias/fundamentos.yaml` incorporando un paso obligatorio de validación y resolución de todas las preguntas abiertas antes de cerrar la ceremonia.

**#18 Tech Architect**: Para solucionar M7, propongo ajustar `ceremonias/fundamentos.yaml` añadiendo un paso de revisión y cierre obligatorio para todas las preguntas abiertas antes de finalizar la ceremonia.

### Paso 4 — Acciones

_completo_

**#19 Scrum Master**: Propuesta:
Problema: Quedaron preguntas abiertas sin resolver en los fundamentos técnicos, afectando la métrica M7.
Evidencia: M7, E0
Cambio: Agregar un control obligatorio en el cierre para verificar que todas las preguntas con dueño estén respondidas antes de avanzar.
Archivo: ceremonias/fundamentos.yaml
Sección: Cierre
Dueño: sm

### Paso 5 — Cierre

_completo_

**#20 Scrum Master**: Decisiones:
- Mantendremos la excelente colaboración y rigor en el Refinement y Sprint Planning que permitieron cumplir la compuerta con el 100 % de las stories en Ready y un S-1 sólido (E3, E7).
- Se propuso ajustar `ceremonias/fundamentos.yaml` para asegurar el cierre de preguntas abiertas.

Pendiente:
- Resolver las preguntas abiertas heredadas del PO para evitar impactar la métrica M7 en futuros ciclos.

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
