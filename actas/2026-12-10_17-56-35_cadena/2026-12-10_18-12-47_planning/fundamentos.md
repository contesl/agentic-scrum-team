# Principios técnicos
- Arquitectura monolítica estándar con Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Validación estricta en backend de turnos, huecos y reglas de solapamiento (incluyendo descanso activo) para evitar inconsistencias de agenda.
- Cobertura de pruebas obligatoria mediante pytest (unitaria e integración) y Selenium (E2E) con registro de ejecución para cada cambio.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante control de acceso estricto bajo la ruta privada `/panel-psicologa` con autenticación obligatoria.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE para pruebas unitarias de cálculo de huecos, integración con MySQL y E2E con Selenium para los flujos del panel.
- P1: El modo vacaciones detiene tanto las reservas de pacientes como la creación de citas a mano por parte de la psicóloga en el panel.
- P2: Una cita creada a mano en el panel queda directamente en estado "confirmada".
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan automáticamente, pero la psicóloga recibe una advertencia al guardar la configuración y deberá gestionarlas o cancelarlas manualmente desde su panel.

# Preguntas abiertas y riesgos
- Riesgo técnico: La regla de solapamiento con descanso activo en citas existentes migradas de la versión anterior requiere una consulta de validación robusta en MySQL para evitar condiciones de carrera.