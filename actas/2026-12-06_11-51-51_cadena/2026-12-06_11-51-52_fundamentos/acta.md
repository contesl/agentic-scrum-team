# Acta: fundamentos — 2026-12-06_11-51-52_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-06T11:51:52-03:00
- **Fin**: 2026-12-06T11:52:13-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 2)
- **Turnos usados**: 9 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-06_11-51-51_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se revisó el contexto y los requerimientos técnicos (Python, Django, MySQL, pytest y Selenium).
- Se analizaron las tres historias del panel de la psicóloga (configuración semanal, vacaciones y gestión de citas) junto con las reglas de solapamiento y descanso.

**Pendiente**
- Aclarar con el PO si el modo vacaciones impide que la psicóloga cree citas a mano.
- Definir el estado inicial de una cita creada a mano ("pendiente" o "confirmada").
- Determinar qué ocurre con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de vacaciones al modificar la configuración.

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: Principios técnicos:
- Arquitectura basada en Django (Python) con persistencia en MySQL, respetando los esquemas de datos existentes de configuración, citas y vacaciones.
- Cobertura de pruebas obligatoria mediante pytest para pruebas unitarias e integración, y Selenium para pruebas E2E, garantizando evidencia de ejecución.
- Validaciones estrictas en el backend para la generación de huecos semanales, reglas de solapamiento (incluyendo descanso configurado) y restricciones de turnos y vacaciones.

Decisiones:
- Se implementará la lógica de negocio de disponibilidad y solapamiento directamente en modelos/servicios de Django para asegurar la integridad de la agenda.
- Las vistas y formularios del panel privado en `/panel-psicologa` utilizarán los mecanismos nativos de Django con adaptación responsive.

Preguntas abiertas y riesgos:
- Riesgo técnico: La regla sobre cómo tratar citas existentes que queden dentro de un periodo de vacaciones o fuera de la disponibilidad actualizada necesita definición del PO.
- Pregunta abierta: ¿En qué estado exacto queda una cita creada a mano en el panel (pendiente o confirmada)?
- Pregunta abierta: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel?

### Paso 2 — Aportes

_terminó porque en una vuelta nadie agregó nada_

**#2 Quality Engineer**: Proponemos como estándares de testing: pytest para pruebas unitarias y de integración de la lógica de negocio (como el cálculo de huecos, solapamiento de turnos incluyendo descansos y restricciones de fecha) y Selenium para las pruebas E2E del panel de la psicóloga en los flujos principales (configuración de disponibilidad, modo vacaciones y gestión de citas). Toda funcionalidad debe incluir su cobertura de pruebas correspondiente y dejar evidencia de ejecución.

**#3 Product Owner**: Como PO, valido que los requisitos no funcionales (Python, Django, MySQL y la obligatoriedad de pruebas unitarias/integración con pytest y E2E con Selenium) son adecuados para asegurar la estabilidad, la persistencia de los datos existentes y el correcto funcionamiento de las reglas de negocio (como el cálculo de huecos y la regla de solapamiento con descanso). 

Paso.

**#4 Tech Architect**: _(pasó)_

**#5 Quality Engineer**: _(pasó)_

**#6 Product Owner**: _(pasó)_

**#7 Tech Architect**: _(pasó)_

### Paso 3 — Documento de fundamentos

_completo_

**#8 Tech Architect**: # Principios técnicos
- Arquitectura robusta basada en Python y Django, conectada a una base de datos MySQL, respetando estrictamente los esquemas y datos existentes de configuración, citas y vacaciones.
- Cobertura de pruebas obligatoria: pruebas unitarias e integración con pytest para validar la lógica de negocio crítica (cálculo de huecos semanales, reglas de solapamiento incluyendo descansos, y restricciones de turnos/vacaciones), y pruebas End-to-End (E2E) con Selenium para los flujos principales del panel de la psicóloga.
- Cada ejecución de pruebas debe generar y dejar un registro con evidencia clara (qué se corrió, cuándo y con qué resultado).
- Diseño web sencillo, modular y responsive en `/panel-psicologa` bajo autenticación previa.

# Decisiones
- Se implementará la lógica de negocio y validaciones de disponibilidad, turnos y solapamiento directamente en la capa de servicios y modelos de Django para garantizar la integridad transaccional en MySQL.
- Se reutilizarán y respetarán los modelos de datos existentes de la versión anterior de la aplicación sin alterar sus estructuras de base de datos base.
- Se estructurarán las pruebas automatizadas (pytest y Selenium) dentro del pipeline de desarrollo para asegurar que ninguna funcionalidad se entregue sin su respectiva validación y evidencia.

# Preguntas abiertas y riesgos
- Riesgo técnico: Falta de definición sobre qué sucede con las citas ya agendadas que queden fuera de la disponibilidad o dentro de un periodo de vacaciones al modificar la configuración.
- Pregunta abierta al PO: ¿En qué estado inicial queda una cita creada a mano en el panel ("pendiente" o "confirmada")?
- Pregunta abierta al PO: ¿El modo vacaciones impide también que la psicóloga cree citas a mano en el panel o solo detiene las reservas públicas?

### Paso 4 — Cierre

_completo_

**#9 Scrum Master**: **Decisiones**
- Se revisó el contexto y los requerimientos técnicos (Python, Django, MySQL, pytest y Selenium).
- Se analizaron las tres historias del panel de la psicóloga (configuración semanal, vacaciones y gestión de citas) junto con las reglas de solapamiento y descanso.

**Pendiente**
- Aclarar con el PO si el modo vacaciones impide que la psicóloga cree citas a mano.
- Definir el estado inicial de una cita creada a mano ("pendiente" o "confirmada").
- Determinar qué ocurre con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de vacaciones al modificar la configuración.

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
