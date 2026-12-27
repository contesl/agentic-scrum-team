# Principios técnicos
- Arquitectura basada en Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Separación de responsabilidades mediante vistas en Django y lógica de negocio encapsulada para el cálculo de huecos, validación de turnos y aplicación estricta de las reglas de solapamiento (incluyendo el descanso activo).
- Estrategia de pruebas obligatoria: pruebas unitarias y de integración con pytest para la lógica y persistencia, y pruebas E2E con Selenium para los flujos en `/panel-psicologa`. Toda ejecución dejará un registro de evidencia.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante el acceso restringido y autenticado al panel bajo `/panel-psicologa` tras iniciar sesión en `/acceso-psicologa`, garantizando que solo la psicóloga autorizada pueda consultarlos o gestionarlos. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- P1: El modo vacaciones solo detiene las reservas públicas de pacientes; la psicóloga puede seguir creando citas a mano en el panel si lo necesita.
- P2: Una cita creada a mano por la psicóloga queda directamente en estado "confirmada", ya que fue acordada y registrada por ella misma.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan ni cancelan automáticamente, pero la psicóloga recibe una advertencia para que las revise y gestione manualmente si corresponde.

# Preguntas abiertas y riesgos
- (Ninguna pregunta abierta)