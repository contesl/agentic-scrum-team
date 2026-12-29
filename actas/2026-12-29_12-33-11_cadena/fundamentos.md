# Principios técnicos
- Arquitectura basada en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y persistir la configuración existente, citas y periodos de vacaciones.
- Cobertura estricta de pruebas automatizadas obligatorias: pytest para pruebas unitarias e de integración, y Selenium para pruebas E2E, generando evidencia de ejecución.
- Validaciones de negocio y solapamiento de horarios (incluyendo el descanso activo por modalidad) implementadas en la capa de lógica del backend antes de la persistencia.
- Protección de datos personales (nombre, teléfono, email de los pacientes): Se almacenarán de forma cifrada o protegida en la base de datos MySQL, aplicando controles de acceso estrictos limitados exclusivamente al panel privado de la psicóloga bajo `/panel-psicologa`. Se solicitará al PO que marque como sensibles las stories que traten directamente estos datos personales.

# Decisiones
- Se estructurará el panel bajo las rutas de `/panel-psicologa` protegidas por el control de acceso en `/acceso-psicologa`.
- El modo vacaciones impide tanto la reserva por parte de los pacientes como la creación manual de citas por parte de la psicóloga en el panel.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que al ser acordada de forma directa (por ejemplo, por teléfono), no requiere un paso posterior de aprobación.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones conservan su estado y horario actual en la base de datos, pero se le muestra un aviso destacado a la psicóloga en su panel para que pueda revisarlas, reubicarlas o cancelarlas manualmente si corresponde.

# Preguntas abiertas y riesgos
*(No hay preguntas abiertas pendientes en este momento)*