# Acta: fundamentos — 2026-12-07_13-39-10_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-07T13:39:10-03:00
- **Fin**: 2026-12-07T13:40:35-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 2)
- **Turnos usados**: 9 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-07_13-39-09_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se acordó utilizar Django, Python y MySQL para respetar la estructura de datos existente.
- Se definió el uso de pytest para pruebas unitarias e integración, y Selenium para E2E.
- Se estableció validar la regla de solapamiento con descanso en la capa de negocio y asegurar los datos en el panel privado.

**Pendiente**
- Riesgo técnico sobre el impacto del recálculo de huecos en la performance. (Dueño: TA)
- Pregunta sobre si el modo vacaciones impide que la psicóloga cree citas a mano. (Dueño: PO)
- Pregunta sobre el estado inicial de una cita creada a mano. (Dueño: PO)
- Pregunta sobre el manejo de citas agendadas que quedan fuera de la nueva disponibilidad o dentro de vacaciones. (Dueño: PO)

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: Principios técnicos:
- Arquitectura monolítica estándar en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y reutilizar la estructura existente de configuración, citas y vacaciones.
- Validación estricta en la capa de negocio (servicios o modelos de Django) para la regla de solapamiento de turnos, considerando el descanso activo según la modalidad.
- Cobertura de pruebas obligatoria mediante pytest para validaciones unitarias e integración de la lógica de huecos, y Selenium para la automatización E2E del panel en `/panel-psicologa`.

Decisiones:
- Se utilizará la autenticación estándar de Django ajustada al usuario de desarrollo bajo `/acceso-psicologa`.

Preguntas abiertas y riesgos:
- Riesgo técnico: ¿Cómo impactará el recálculo masivo de huecos semanales en la performance si se modifican los parámetros de duración o descanso con citas existentes?
- Pregunta para el PO: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes?
- Pregunta para el PO: ¿En qué estado queda una cita creada a mano ("pendiente" o "confirmada")?
- Pregunta para el PO: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración?

### Paso 2 — Aportes

_terminó porque en una vuelta nadie agregó nada_

**#2 Quality Engineer**: Como estándares de testing para este proyecto con Django y pytest, propongo:
1. Pruebas unitarias con pytest para toda la lógica de cálculo de huecos, solapamiento de turnos (incluyendo el descanso activo/inactivo) y validaciones de turnos.
2. Pruebas de integración para las vistas del panel de la psicóloga (configuración semanal, vacaciones y gestión CRUD de citas) interactuando con la base de datos MySQL mediante la factoría de Django.
3. Pruebas E2E automatizadas con Selenium para flujos críticos (crear una cita respetando los huecos disponibles y activar el modo vacaciones).
4. Datos de prueba estables y reutilizables mediante fixtures de pytest que simulen la base de datos previa de la psicóloga.

**#3 Product Owner**: _(pasó)_

**#4 Tech Architect**: Tomamos los estándares de testing propuestos por el QE. Respecto a las preguntas abiertas sobre el negocio (estado de citas creadas a mano, impacto del modo vacaciones en citas manuales y comportamiento de citas preexistentes al cambiar la configuración), quedan asignadas al PO para su aclaración en el Backlog Refinement.

Decisiones actualizadas:
- Se implementarán pruebas unitarias y de integración con pytest para el cálculo de huecos, solapamientos con descanso y vistas del panel.
- Se realizarán pruebas E2E con Selenium para los flujos principales del panel de la psicóloga.
- Se utilizarán fixtures en pytest para mockear y respetar la estructura de datos existente en MySQL.

**#5 Quality Engineer**: _(pasó)_

**#6 Product Owner**: _(pasó)_

**#7 Tech Architect**: _(pasó)_

### Paso 3 — Documento de fundamentos

_completo_

**#8 Tech Architect**: # Principios técnicos

- Arquitectura monolítica estándar en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y reutilizar la estructura existente de configuración, citas y vacaciones.
- Validación estricta en la capa de negocio (servicios o modelos de Django) para la regla de solapamiento de turnos, considerando el descanso activo según la modalidad.
- Cobertura de pruebas obligatoria mediante pytest para validaciones unitarias e integración de la lógica de huecos, y Selenium para la automatización E2E del panel en `/panel-psicologa`.
- Protección de datos personales: los datos de pacientes (nombre y teléfono) almacenados en las citas se protegen mediante el control de acceso estricto del panel privado (`/panel-psicologa`) que requiere sesión iniciada (`/acceso-psicologa`). El PO marcará como sensibles las stories que involucren estos datos.

# Decisiones

- Se utilizará la autenticación estándar de Django ajustada al usuario de desarrollo bajo `/acceso-psicologa`.
- Se implementarán pruebas unitarias y de integración con pytest para el cálculo de huecos, solapamientos con descanso y vistas del panel.
- Se realizarán pruebas E2E con Selenium para los flujos principales del panel de la psicóloga.
- Se utilizarán fixtures en pytest para simular y respetar la estructura de datos existente en MySQL.

# Preguntas abiertas y riesgos

- Riesgo técnico: ¿Cómo impactará el recálculo masivo de huecos semanales en la performance si se modifican los parámetros de duración o descanso con citas existentes? (Dueño: TA)
- ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#9 Scrum Master**: **Decisiones**
- Se acordó utilizar Django, Python y MySQL para respetar la estructura de datos existente.
- Se definió el uso de pytest para pruebas unitarias e integración, y Selenium para E2E.
- Se estableció validar la regla de solapamiento con descanso en la capa de negocio y asegurar los datos en el panel privado.

**Pendiente**
- Riesgo técnico sobre el impacto del recálculo de huecos en la performance. (Dueño: TA)
- Pregunta sobre si el modo vacaciones impide que la psicóloga cree citas a mano. (Dueño: PO)
- Pregunta sobre el estado inicial de una cita creada a mano. (Dueño: PO)
- Pregunta sobre el manejo de citas agendadas que quedan fuera de la nueva disponibilidad o dentro de vacaciones. (Dueño: PO)

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
