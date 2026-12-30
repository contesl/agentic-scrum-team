# Principios técnicos
- Lenguaje Python con framework web Django y base de datos MySQL, respetando estrictamente el esquema de datos y la configuración previa de la versión anterior.
- Validación robusta de solapamiento de turnos que incluye automáticamente el tiempo de descanso configurado por modalidad.
- Protección de datos personales (nombres y teléfonos de los pacientes en las citas): cifrado en tránsito mediante HTTPS, control de acceso estricto al panel protegido por `/acceso-psicologa` y buenas prácticas de seguridad en Django para almacenamiento y consultas, requiriendo que el PO marque las stories correspondientes como sensibles.
- Estándares de testing obligatorios:
  - Pruebas unitarias con `pytest` para la lógica de cálculo de huecos y solapamientos.
  - Pruebas de integración con `pytest` para vistas y modelos en Django.
  - Pruebas E2E con `Selenium` para los flujos críticos del panel.
  - Uso de fixtures para simular datos previos y escenarios de vacaciones y citas.

# Decisiones
- P1: El modo vacaciones solo detiene las reservas de pacientes; la psicóloga siempre puede crear citas a mano si lo necesita.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la acuerda y la registra ella misma.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan ni se modifican automáticamente, pero la psicóloga recibe una advertencia en el panel para revisarlas y gestionarlas manualmente.

# Preguntas abiertas y riesgos
- (Ninguna pregunta abierta)