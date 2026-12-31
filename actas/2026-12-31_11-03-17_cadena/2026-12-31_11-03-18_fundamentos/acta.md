> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: fundamentos — 2026-12-31_11-03-18_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-31T11:03:18-03:00
- **Fin**: 2026-12-31T11:03:28-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 1)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-31_11-03-17_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

Decisiones:
- Se acordó utilizar la arquitectura basada en Django (MVT) con MySQL, separando la lógica de negocio en servicios dedicados para rejillas, solapamientos y vacaciones.
- Se definió el uso de pytest para pruebas unitarias/integración y Selenium para E2E, además de la protección de datos en el panel privado.
- Se aprobó el uso de Django ORM para la persistencia y validación de citas con reglas de solapamiento y descanso.

Pendiente:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico 1: Incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: Principios técnicos:
- Arquitectura basada en Django siguiendo el patrón MVT (Model-View-Template) con base de datos MySQL, asegurando la compatibilidad con el esquema de datos existente de la versión anterior.
- Separación clara de la lógica de negocio en servicios dedicados para el cálculo de rejillas de disponibilidad, reglas de solapamiento y gestión de vacaciones.
- Cobertura de pruebas obligatoria mediante pytest para pruebas unitarias e de integración, y Selenium para las pruebas E2E del panel de la psicóloga.

Decisiones:
- Se utilizará Django ORM para la persistencia y validación de las citas, asegurando que las reglas de solapamiento con descanso se apliquen tanto en la creación como en la edición.

Preguntas abiertas y riesgos:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico 1: Incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.

### Paso 2 — Aportes

_terminó por su límite de vueltas_

**#2 Quality Engineer**: Como estándares de testing para este módulo, propongo:
1. **Pruebas unitarias (pytest)** para validar la lógica de cálculo de la rejilla semanal (con y sin descanso) y la regla de solapamiento de citas.
2. **Pruebas de integración (pytest)** para la persistencia de la configuración, los periodos de vacaciones y la creación/edición de citas validando huecos disponibles.
3. **Pruebas E2E (Selenium)** para el flujo completo en el panel de la psicóloga (configurar disponibilidad, activar modo vacaciones y gestionar citas).
4. **Datos de prueba y casos límite**: probar límites de duración (15 y 240 min), descanso máximo (120 min), días hacia adelante (7 y 365), solapamientos exactos con y sin descanso activo, y estados de citas.

**#3 Product Owner**: _(pasó)_

**#4 Tech Architect**: Tomando los estándares de testing propuestos por el Quality Engineer, confirmo que se integrarán en la arquitectura de desarrollo y pruebas con pytest y Selenium. Respecto a las preguntas abiertas P1, P2 y P3, sigo a la espera de la aclaración por parte del PO.

### Paso 3 — Documento de fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django siguiendo el patrón MVT (Model-View-Template) con base de datos MySQL, asegurando la compatibilidad con el esquema de datos existente de la versión anterior.
- Separación clara de la lógica de negocio en servicios dedicados para el cálculo de rejillas de disponibilidad, reglas de solapamiento y gestión de vacaciones.
- Cobertura de pruebas obligatoria mediante pytest para pruebas unitarias e de integración (validando lógica de rejillas, solapamientos, persistencia y casos límite), y Selenium para las pruebas E2E del panel de la psicóloga.
- Protección de datos personales: Los datos sensibles de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante acceso restringido al panel privado de la psicóloga (`/panel-psicologa`) con autenticación obligatoria y control de sesiones en Django. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- Se utilizará Django ORM para la persistencia y validación de las citas, asegurando que las reglas de solapamiento con descanso se apliquen tanto en la creación como en la edición.

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico 1: Incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: Decisiones:
- Se acordó utilizar la arquitectura basada en Django (MVT) con MySQL, separando la lógica de negocio en servicios dedicados para rejillas, solapamientos y vacaciones.
- Se definió el uso de pytest para pruebas unitarias/integración y Selenium para E2E, además de la protección de datos en el panel privado.
- Se aprobó el uso de Django ORM para la persistencia y validación de citas con reglas de solapamiento y descanso.

Pendiente:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico 1: Incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
