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
- (Ninguna decisión cerrada en esta sesión)

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)