# Principios técnicos
- Arquitectura basada en Django siguiendo el patrón MVT (Model-View-Template) con base de datos MySQL, asegurando la compatibilidad con el esquema de datos existente de la versión anterior.
- Separación clara de la lógica de negocio en servicios dedicados para el cálculo de rejillas de disponibilidad, reglas de solapamiento y gestión de vacaciones.
- Cobertura de pruebas obligatoria mediante pytest para pruebas unitarias e de integración (validando lógica de rejillas, solapamientos, persistencia y casos límite), y Selenium para las pruebas E2E del panel de la psicóloga.
- Protección de datos personales: Los datos sensibles de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante acceso restringido al panel privado de la psicóloga (`/panel-psicologa`) con autenticación obligatoria y control de sesiones en Django. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- Se utilizará Django ORM para la persistencia y validación de las citas, asegurando que las reglas de solapamiento con descanso se apliquen tanto en la creación como en la edición.
- P1: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga siempre puede crear citas a mano en su panel si lo necesita.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada", ya que la psicóloga la está agendando de forma directa.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se cancelan automáticamente; se mantienen en su estado actual para que la psicóloga las revise y decida manualmente si las reagenda o cancela.

# Preguntas abiertas y riesgos
- Riesgo técnico 1: Incompatibilidades en la estructura de datos existente en MySQL respecto al nuevo cálculo de descansos y rejillas.