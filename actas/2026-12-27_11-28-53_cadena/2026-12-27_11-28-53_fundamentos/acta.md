> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). Revisalo antes de usarlo.

# Acta: fundamentos — 2026-12-27_11-28-53_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-27T11:28:53-03:00
- **Fin**: 2026-12-27T11:29:14-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 1)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-27_11-28-53_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

Decisiones:
- Ninguna decisión cerrada en esta sesión.

Pendiente:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: Principios técnicos:
- Arquitectura basada en Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Separación de responsabilidades mediante vistas basadas en clases de Django y servicios de negocio dedicados al cálculo de huecos y validación de solapamientos con descanso.
- Estrategia de pruebas robusta: pytest para pruebas unitarias y de integración de la lógica de disponibilidad y citas, y Selenium para pruebas E2E de los flujos del panel.

Decisiones:
- (Ninguna por el momento)

Preguntas abiertas y riesgos:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 2 — Aportes

_terminó por su límite de vueltas_

**#2 Quality Engineer**: Como Quality Engineer, propongo los siguientes estándares de testing para el proyecto:
- **Tipos de prueba**: 
  - Pruebas unitarias (pytest) para validar la lógica de cálculo de huecos, solapamiento de turnos (incluyendo descanso activo) y validaciones de duración/vacaciones.
  - Pruebas de integración (pytest) para asegurar la persistencia en MySQL y la correcta lectura/escritura de los datos existentes.
  - Pruebas E2E (Selenium) para verificar el flujo completo de la psicóloga en `/panel-psicologa`: configuración semanal, modo vacaciones, creación y gestión de citas.
- **Datos de prueba**: Mantener un conjunto de datos base (fixtures en pytest) que repliquen la estructura de la versión anterior para verificar el respeto de la configuración previa y citas existentes.
- **Automatización y Evidencia**: Toda la suite debe ejecutarse de forma automatizada, generando un reporte de ejecución con fecha, hora y resultado como evidencia obligatoria de entrega.

**#3 Product Owner**: _(pasó)_

**#4 Tech Architect**: Tomó los estándares de testing propuestos por el QE para integrarlos en el diseño técnico y en la estrategia de pruebas de pytest y Selenium. Respecto a las preguntas abiertas P1, P2 y P3, sigo a la espera de la clarificación del PO.

### Paso 3 — Documento de fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Arquitectura basada en Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Separación de responsabilidades mediante vistas en Django y lógica de negocio encapsulada para el cálculo de huecos, validación de turnos y aplicación estricta de las reglas de solapamiento (incluyendo el descanso activo).
- Estrategia de pruebas obligatoria: pruebas unitarias y de integración con pytest para la lógica y persistencia, y pruebas E2E con Selenium para los flujos en `/panel-psicologa`. Toda ejecución dejará un registro de evidencia.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante el acceso restringido y autenticado al panel bajo `/panel-psicologa` tras iniciar sesión en `/acceso-psicologa`, garantizando que solo la psicóloga autorizada pueda consultarlos o gestionarlos. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- (Ninguna decisión cerrada en esta sesión)

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: Decisiones:
- Ninguna decisión cerrada en esta sesión.

Pendiente:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
