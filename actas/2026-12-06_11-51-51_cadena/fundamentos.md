# Principios técnicos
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