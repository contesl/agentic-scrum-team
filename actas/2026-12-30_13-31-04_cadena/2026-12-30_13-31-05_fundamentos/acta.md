> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: fundamentos — 2026-12-30_13-31-05_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-30T13:31:05-03:00
- **Fin**: 2026-12-30T13:31:28-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 1)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-30_13-31-04_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- (Ninguna decisión cerrada en esta sesión)

**Pendiente**
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: Principios técnicos:
- Python con Django y MySQL, respetando el esquema de datos existente en la versión anterior.
- Validación estricta de solapamiento de turnos incluyendo descansos configurados tanto en capa de aplicación como a nivel de base de datos si aplica.
- Cobertura de pruebas obligatoria con pytest para lógica unitaria/integración y Selenium para pruebas E2E.

Decisiones:
- (Ninguna todavía)

Preguntas abiertas y riesgos:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 2 — Aportes

_terminó por su límite de vueltas_

**#2 Quality Engineer**: Como QE, propongo que sigamos estos estándares de testing:
- **Pruebas unitarias (pytest)** para validar la lógica de cálculo de huecos, solapamientos (incluyendo el descanso activo) y validaciones de turnos.
- **Pruebas de integración (pytest)** sobre las vistas y el modelo de datos de Django para asegurar que se respetan los datos existentes en la base y las reglas de negocio.
- **Pruebas E2E (Selenium)** para verificar los flujos críticos en el panel de la psicóloga (configurar disponibilidad, modo vacaciones, gestión de citas).
- **Datos de prueba:** fixtures específicos para simular configuraciones previas, periodos de vacaciones y solapamientos de citas.

**#3 Product Owner**: Como PO, valido que los requisitos no funcionales son adecuados para una aplicación de uso individual sin alta concurrencia; respecto a los datos personales (nombre y teléfono de los pacientes en las citas), confirmo que la aplicación debe cumplir con la normativa de protección de datos aplicable.

Paso.

**#4 Tech Architect**: _(pasó)_

### Paso 3 — Documento de fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Lenguaje Python con framework web Django y base de datos MySQL, respetando estrictamente el esquema de datos y la configuración previa de la versión anterior.
- Validación robusta de solapamiento de turnos que incluye automáticamente el tiempo de descanso configurado por modalidad.
- Protección de datos personales (nombres y teléfonos de los pacientes en las citas): cifrado en tránsito mediante HTTPS, control de acceso estricto al panel protegido por `/acceso-psicologa` y buenas prácticas de seguridad en Django para almacenamiento y consultas, requiriendo que el PO marque las stories correspondientes como sensibles.
- Estándares de testing obligatorios:
  - Pruebas unitarias con `pytest` para la lógica de cálculo de huecos y solapamientos.
  - Pruebas de integración con `pytest` para vistas y modelos en Django.
  - Pruebas E2E con `Selenium` para los flujos críticos del panel.
  - Uso de fixtures para simular datos previos y escenarios de vacaciones y citas.

# Decisiones
- (Ninguna decisión cerrada en esta sesión)

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- (Ninguna decisión cerrada en esta sesión)

**Pendiente**
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
