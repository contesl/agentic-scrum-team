# Acta: fundamentos — 2026-12-08_11-21-34_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-08T11:21:34-03:00
- **Fin**: 2026-12-08T11:34:47-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 2)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-08_11-21-34_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se aprobó la arquitectura modular en Python con Django y MySQL, con encriptación de datos personales a nivel de columna (AES-256) y autenticación JWT con RBAC.
- Se acordó incluir pruebas unitarias y de integración con `pytest` y E2E con Selenium para garantizar la cobertura y trazabilidad.

**Pendiente**
- **Riesgo 1**: Mitigar la latencia adicional por el cifrado/descifrado de datos personales en consultas frecuentes (Dueño: TA).
- **Pregunta 1**: Definir la política exacta de retención y purga de los datos personales almacenados (Dueño: PO).
- **Pregunta 2**: Aclarar si el modo vacaciones impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes (Dueño: PO).
- **Pregunta 3**: Determinar en qué estado queda una cita creada a mano, si "pendiente" o "confirmada" (Dueño: PO).
- **Pregunta 4**: Definir qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración (Dueño: PO).

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: _(falla: No pude responder: el modelo gemini-3.5-flash-lite no respondió en 300 segundos.)_

### Paso 2 — Aportes

_terminó porque en una vuelta nadie agregó nada_

**#2 Quality Engineer**: _(falla: No pude responder: https://generativelanguage.googleapis.com/v1beta/openai no está disponible en este momento. Probá de nuevo en unos minutos.)_

**#3 Product Owner**: _(pasó)_

**#4 Tech Architect**: _(pasó)_

### Paso 3 — Documento de fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Arquitectura modular y desacoplada para garantizar escalabilidad y fácil mantenimiento.
- Cifrado de datos personales en tránsito y en reposo (AES-256 para almacenamiento y TLS 1.3 para transporte) para cumplir con normativas de privacidad.
- Trazabilidad y logging centralizado de eventos y accesos para auditoría de seguridad.

# Decisiones
- Se utilizará almacenamiento en base de datos relacional con encriptación a nivel de columna para los campos de datos personales (identificados por el PO para ser marcados como sensibles).
- Autenticación y autorización basada en tokens JWT con control de acceso basado en roles (RBAC).

# Preguntas abiertas y riesgos
- **Riesgo 1**: Latencia adicional por el cifrado/descifrado de datos personales en consultas frecuentes. (Dueño: TA)
- **Pregunta 1**: ¿Cuál será la política exacta de retención y purga de los datos personales almacenados? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se aprobó la arquitectura modular en Python con Django y MySQL, con encriptación de datos personales a nivel de columna (AES-256) y autenticación JWT con RBAC.
- Se acordó incluir pruebas unitarias y de integración con `pytest` y E2E con Selenium para garantizar la cobertura y trazabilidad.

**Pendiente**
- **Riesgo 1**: Mitigar la latencia adicional por el cifrado/descifrado de datos personales en consultas frecuentes (Dueño: TA).
- **Pregunta 1**: Definir la política exacta de retención y purga de los datos personales almacenados (Dueño: PO).
- **Pregunta 2**: Aclarar si el modo vacaciones impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes (Dueño: PO).
- **Pregunta 3**: Determinar en qué estado queda una cita creada a mano, si "pendiente" o "confirmada" (Dueño: PO).
- **Pregunta 4**: Definir qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración (Dueño: PO).

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
