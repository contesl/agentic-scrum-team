# Acta: fundamentos — 2026-12-10_17-56-36_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-10T17:56:36-03:00
- **Fin**: 2026-12-10T17:57:09-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 1)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-10_17-56-35_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

Decisiones:
- Se adoptaron los principios técnicos basados en arquitectura monolítica con Django y MySQL, validación estricta en backend y obligatoriedad de pruebas con pytest y Selenium.

Pendiente:
- P1: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano ("pendiente" o "confirmada")? (Dueño: PO)
- P3: ¿Qué sucede con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones al cambiar la configuración? (Dueño: PO)
- Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: Principios técnicos:
- Arquitectura monolítica estándar con Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Validación estricta en backend de turnos, huecos y reglas de solapamiento (incluyendo descanso activo) para evitar inconsistencias de agenda.
- Cobertura de pruebas obligatoria mediante pytest (unitaria/integración) y Selenium (E2E) con registro de ejecución.

Decisiones:
- (Ninguna todavía).

Preguntas abiertas y riesgos:
- P1: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano ("pendiente" o "confirmada")? (Dueño: PO)
- P3: ¿Qué sucede con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones al cambiar la configuración? (Dueño: PO)
- Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.

### Paso 2 — Aportes

_terminó por su límite de vueltas_

**#2 Quality Engineer**: Como estándares de testing, propongo:
- Pruebas unitarias con `pytest` para la lógica de cálculo de huecos, solapamiento de turnos (incluyendo el descanso activo/inactivo) y validaciones de turnos.
- Pruebas de integración para asegurar la correcta persistencia y lectura de la disponibilidad, vacaciones y citas en MySQL con Django.
- Pruebas E2E con Selenium para validar los flujos críticos en el panel de la psicóloga (`/panel-psicologa`), como la configuración semanal, el modo vacaciones y la gestión de citas.
- Datos de prueba específicos para casos límite: solapamiento con descanso, turnos con y sin descanso, periodos de vacaciones y rangos de fechas.

**#3 Product Owner**: _(pasó)_

**#4 Tech Architect**: Acepto los estándares de testing propuestos por QE, incorporando la validación estricta de solapamientos con descanso y la persistencia en MySQL mediante pytest y Selenium. Respecto a las preguntas abiertas P1, P2 y P3, sQuedan pendientes de definición por parte del PO.

### Paso 3 — Documento de fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Arquitectura monolítica estándar con Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Validación estricta en backend de turnos, huecos y reglas de solapamiento (incluyendo descanso activo) para evitar inconsistencias de agenda.
- Cobertura de pruebas obligatoria mediante pytest (unitaria e integración) y Selenium (E2E) con registro de ejecución para cada cambio.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante control de acceso estricto bajo la ruta privada `/panel-psicologa` con autenticación obligatoria.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE para pruebas unitarias de cálculo de huecos, integración con MySQL y E2E con Selenium para los flujos del panel.

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano ("pendiente" o "confirmada")? (Dueño: PO)
- P3: ¿Qué sucede con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones al cambiar la configuración? (Dueño: PO)
- Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: Decisiones:
- Se adoptaron los principios técnicos basados en arquitectura monolítica con Django y MySQL, validación estricta en backend y obligatoriedad de pruebas con pytest y Selenium.

Pendiente:
- P1: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano ("pendiente" o "confirmada")? (Dueño: PO)
- P3: ¿Qué sucede con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones al cambiar la configuración? (Dueño: PO)
- Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
