> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: fundamentos — 2026-12-29_12-33-12_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-29T12:33:12-03:00
- **Fin**: 2026-12-29T12:33:27-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 1)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-29_12-33-11_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

Decisiones:
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.
- El modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.

Pendiente:
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: Principios técnicos:
- Arquitectura basada en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y persistir la configuración existente, citas y periodos de vacaciones.
- Cobertura estricta de pruebas automatizadas obligatorias: pytest para pruebas unitarias e de integración, y Selenium para pruebas E2E, generando evidencia de ejecución.
- Validaciones de negocio y solapamiento de horarios (incluyendo el descanso activo por modalidad) implementadas en la capa de lógica del backend antes de la persistencia.

Decisiones:
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.

Preguntas abiertas y riesgos:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 2 — Aportes

_terminó por su límite de vueltas_

**#2 Quality Engineer**: Como QE, propongo los siguientes estándares de testing:
- Pruebas unitarias con `pytest` para las reglas de negocio (cálculo de huecos según duración y descanso, solapamiento de citas incluyendo el descanso, y validación de días hacia adelante).
- Pruebas de integración con `pytest` y la base de datos MySQL para verificar la persistencia y lectura de la configuración, vacaciones y citas respetando los datos existentes.
- Pruebas E2E con `Selenium` para cubrir los flujos clave en el panel de la psicóloga (`/panel-psicologa`), asegurando el funcionamiento responsive y los mensajes de éxito/error.
- Datos de prueba: contar con fixtures predefinidas para la configuración semanal, periodos de vacaciones activos y un conjunto de citas con distintos estados y solapamientos.

**#3 Product Owner**: Como PO, valido que los requisitos funcionales y de negocio están claros en la Feature F-1. Respecto a los requisitos no funcionales (como el uso de Django, Python, MySQL y la obligatoriedad de pruebas), tienen total sentido para asegurar la compatibilidad con los datos existentes de la versión anterior de la aplicación. 

Aprovecho para responder una de las preguntas abiertas de negocio que figuran en la Historia 2:
- ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? **Decido que el modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.**

Paso.

**#4 Tech Architect**: Principios técnicos:
- Arquitectura basada en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y persistir la configuración existente, citas y periodos de vacaciones.
- Cobertura estricta de pruebas automatizadas obligatorias: pytest para pruebas unitarias e de integración, y Selenium para pruebas E2E, generando evidencia de ejecución.
- Validaciones de negocio y solapamiento de horarios (incluyendo el descanso activo por modalidad) implementadas en la capa de lógica del backend antes de la persistencia.

Decisiones:
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.
- P1: El modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.

Preguntas abiertas y riesgos:
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 3 — Documento de fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y persistir la configuración existente, citas y periodos de vacaciones.
- Cobertura estricta de pruebas automatizadas obligatorias: pytest para pruebas unitarias e de integración, y Selenium para pruebas E2E, generando evidencia de ejecución.
- Validaciones de negocio y solapamiento de horarios (incluyendo el descanso activo por modalidad) implementadas en la capa de lógica del backend antes de la persistencia.
- Protección de datos personales (nombre, teléfono, email de los pacientes): Se almacenarán de forma cifrada o protegida en la base de datos MySQL, aplicando controles de acceso estrictos limitados exclusivamente al panel privado de la psicóloga bajo `/panel-psicologa`. Se solicitará al PO que marque como sensibles las stories que traten directamente estos datos personales.

# Decisiones
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.
- El modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.

# Preguntas abiertas y riesgos
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: Decisiones:
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.
- El modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.

Pendiente:
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
