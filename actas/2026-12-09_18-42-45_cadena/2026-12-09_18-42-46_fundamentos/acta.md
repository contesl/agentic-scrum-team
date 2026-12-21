# Acta: fundamentos — 2026-12-09_18-42-46_fundamentos

## Datos de la corrida

- **Ceremonia**: fundamentos
- **Objetivo**: Definir los fundamentos técnicos de la Feature: principios técnicos, decisiones y preguntas abiertas, a partir de la Feature y de los requerimientos técnicos dados, y dejarlos en un documento que usan las ceremonias siguientes.
- **Inicio**: 2026-12-09T18:42:46-03:00
- **Fin**: 2026-12-09T18:43:05-03:00
- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite
- **Límites**: 20 turnos por ceremonia; vueltas por discusión (Aportes: 1)
- **Turnos usados**: 6 de 20
- **Cómo terminó**: completa
- **Cadena**: 2026-12-09_18-42-45_cadena (vuelta 1)

## Resultado por story

No se trató ninguna story.

## Documento

[fundamentos.md](fundamentos.md)

## Decisiones y pendiente

**Decisiones**
- Se adoptaron los estándares de testing propuestos por el QE (cobertura mínima del 80% en lógica de negocio con `pytest`, pruebas de integración con MySQL, pruebas E2E con `Selenium` y generación obligatoria de reportes de evidencia).
- Se acordó utilizar Python con Django y MySQL, respetando y leyendo los datos existentes de configuración, citas y vacaciones de la versión anterior.
- Se fijó la separación estricta de responsabilidades mediante vistas de Django y formularios robustos para la validación de turnos, duraciones, descansos y solapamientos.
- Se estableció la protección de datos personales con acceso restringido al panel privado bajo `/panel-psicologa` tras autenticación en `/acceso-psicologa` y uso de HTTPS, marcando como sensibles las stories correspondientes.

**Pendiente**
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico: El cálculo dinámico del solapamiento sumando el tiempo de descanso activo sobre citas existentes y nuevas puede generar sobrecarga en consultas si no se indexan correctamente los campos de fecha, hora y modalidad en MySQL.

## Conversación

### Paso 1 — Propuesta técnica

_completo_

**#1 Tech Architect**: Principios técnicos:
- Arquitectura basada en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y leer los datos existentes de configuración, citas y vacaciones.
- Separación de responsabilidades mediante vistas basadas en clases o funciones y formularios de Django (Django Forms) para garantizar la validación estricta de solapamientos, descansos y franjas horarias.
- Cobertura integral de pruebas obligatorias utilizando `pytest` para pruebas unitarias e de integración, y `Selenium` para las pruebas E2E, asegurando el registro de ejecución de cada prueba.

Decisiones:
- (Ninguna todavía)

Preguntas abiertas y riesgos:
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico: La regla de solapamiento requiere calcular el tiempo de descanso activo sobre citas existentes y nuevas, lo cual debe implementarse eficientemente en consultas sobre MySQL para evitar condiciones de carrera o falsos positivos.

### Paso 2 — Aportes

_terminó por su límite de vueltas_

**#2 Quality Engineer**: Propongo los siguientes estándares de testing para el equipo:
1. **Pruebas unitarias (pytest)**: Cobertura mínima del 80% en lógica de negocio (cálculo de huecos, validación de turnos, solapamiento de citas incluyendo el descanso).
2. **Pruebas de integración (pytest)**: Validación de consultas y transacciones con MySQL, asegurando que se respeten los datos existentes de la versión anterior.
3. **Pruebas End-to-End (Selenium)**: Casos automatizados para los flujos críticos de la psicóloga (configuración de disponibilidad semanal, activación de vacaciones y creación/edición de citas desde el panel).
4. **Datos de prueba**: Uso de fixtures predecibles que simulen los escenarios límite (duraciones mínimas/máximas de 15 y 240 minutos, descansos activos/inactivos, y reglas de solapamiento).
5. **Evidencia**: Toda ejecución debe generar un reporte de resultados adjunto al pipeline de entrega.

**#3 Product Owner**: _(pasó)_

**#4 Tech Architect**: Excelente propuesta de testing por parte del QE; la incorporo al enfoque técnico y aseguro que el diseño de las vistas y modelos en Django esté desacoplado para facilitar esa cobertura del 80% y las pruebas E2E con Selenium. 

Respecto a las preguntas abiertas P1, P2 y P3, sigo a la espera de la clarificación por parte del PO para definirlas formalmente.

Paso.

### Paso 3 — Documento de fundamentos

_completo_

**#5 Tech Architect**: # Principios técnicos
- Arquitectura basada en Python con Django y MySQL, respetando y leyendo los datos existentes de configuración, citas y vacaciones de la versión anterior.
- Separación estricta de responsabilidades utilizando vistas de Django y formularios robustos para la validación de turnos, duraciones, descansos y reglas de solapamiento.
- Protección de datos personales (nombre, teléfono, email de los pacientes almacenados en las citas): acceso restringido exclusivamente al panel privado bajo `/panel-psicologa` con autenticación obligatoria en `/acceso-psicologa`, y cifrado en tránsito mediante HTTPS. El PO deberá marcar como sensibles las user stories que gestionen estos datos personales.
- Estándares de testing:
  1. Pruebas unitarias (`pytest`): Cobertura mínima del 80% en lógica de negocio (cálculo de huecos, validación de turnos y solapamiento de citas con descanso).
  2. Pruebas de integración (`pytest`): Validación de consultas y transacciones con MySQL, asegurando compatibilidad con los datos previos.
  3. Pruebas End-to-End (`Selenium`): Casos automatizados para los flujos críticos (configuración semanal, modo vacaciones, gestión de citas).
  4. Fixtures y evidencias: Datos de prueba predecibles para escenarios límite y generación obligatoria de reportes de ejecución.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE (cobertura del 80%, pytest, Selenium y evidencias de ejecución).

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico: El cálculo dinámico del solapamiento sumando el tiempo de descanso activo sobre citas existentes y nuevas puede generar sobrecarga en consultas si no se indexan correctamente los campos de fecha, hora y modalidad en MySQL.

### Paso 4 — Cierre

_completo_

**#6 Scrum Master**: **Decisiones**
- Se adoptaron los estándares de testing propuestos por el QE (cobertura mínima del 80% en lógica de negocio con `pytest`, pruebas de integración con MySQL, pruebas E2E con `Selenium` y generación obligatoria de reportes de evidencia).
- Se acordó utilizar Python con Django y MySQL, respetando y leyendo los datos existentes de configuración, citas y vacaciones de la versión anterior.
- Se fijó la separación estricta de responsabilidades mediante vistas de Django y formularios robustos para la validación de turnos, duraciones, descansos y solapamientos.
- Se estableció la protección de datos personales con acceso restringido al panel privado bajo `/panel-psicologa` tras autenticación en `/acceso-psicologa` y uso de HTTPS, marcando como sensibles las stories correspondientes.

**Pendiente**
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico: El cálculo dinámico del solapamiento sumando el tiempo de descanso activo sobre citas existentes y nuevas puede generar sobrecarga en consultas si no se indexan correctamente los campos de fecha, hora y modalidad en MySQL.

## DoR por story

No se trató ninguna story.

## Cambios en el tablero

No hubo cambios en el tablero.
