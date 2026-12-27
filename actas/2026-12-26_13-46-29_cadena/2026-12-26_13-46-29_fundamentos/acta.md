> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: fundamentos — 2026-12-26_13-46-29_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-26T13:46:29-03:00
- **Fin**: 2026-12-26T13:46:51-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 1)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-26_13-46-29_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se adoptaron los estándares de testing con pytest y Selenium sobre arquitectura monolítica en Django y MySQL.

**Pendiente**
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: Principios técnicos:
- Arquitectura basada en Django con patrón MVT y bases de datos MySQL, respetando el esquema de datos existente de la versión anterior.
- Lógica de negocio robusta para el cálculo de huecos, solapamientos de citas y aplicación de descansos a nivel de modelo de Django (validadores y métodos de validación de horarios).
- Pruebas automatizadas obligatorias: unitarias y de integración con pytest, y pruebas E2E con Selenium para validar los flujos del panel.

Decisiones:
- (Ninguna todavía)

Preguntas abiertas y riesgos:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 2 — Aportes

_terminó por su límite de vueltas_

**#2 Quality Engineer**: Como QA, propongo los siguientes estándares de testing para el proyecto:
- **Pruebas unitarias (pytest):** Cobertura obligatoria de las reglas de negocio críticas, en especial el cálculo de huecos de la rejilla semanal, la regla de solapamiento (incluyendo el descanso activo/inactivo) y la validación de los límites de fechas y duraciones.
- **Pruebas de integración (pytest):** Validación de los endpoints de Django, el acceso y la persistencia en MySQL, asegurando que se respeten los datos existentes de configuración y citas.
- **Pruebas E2E (Selenium):** Cobertura de los flujos principales de la psicóloga en el panel (`/panel-psicologa`), como la configuración de horarios, el modo vacaciones y la creación, edición y eliminación de citas.
- **Datos de prueba y casos límite:** Uso de fixtures controlados para probar solapamientos exactos (bordes del descanso), cambios de configuración que invaliden citas existentes y entradas inválidas en formularios.

**#3 Product Owner**: _(pasó)_

**#4 Tech Architect**: Acepto los estándares de testing propuestos por el QE y los incorporaré al enfoque técnico. Respecto a las preguntas abiertas P1, P2 y P3, consulto al PO para poder resolverlas antes de cerrar los fundamentos.

### Paso 3 — Documento de fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Arquitectura monolítica modular basada en Django (Python) y base de datos MySQL, respetando estrictamente el esquema de datos y la persistencia de la versión anterior de la aplicación.
- Seguridad y privacidad de datos personales: los datos de pacientes (nombre, teléfono, email, notas internas) y de la psicóloga se almacenan exclusivamente en tablas protegidas dentro de la base de datos MySQL y solo son accesibles bajo la ruta protegida `/panel-psicologa` previa autenticación en `/acceso-psicologa`.
- Cobertura de pruebas obligatoria: pruebas unitarias e de integración con pytest para validar la lógica de negocio crítica (cálculo de huecos, solapamientos, descansos y validaciones de turnos) y pruebas E2E con Selenium para los flujos principales del panel.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE (unitarias para reglas de negocio y solapamientos, integración para persistencia en MySQL y E2E para flujos de la psicóloga en `/panel-psicologa`).

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se adoptaron los estándares de testing con pytest y Selenium sobre arquitectura monolítica en Django y MySQL.

**Pendiente**
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
