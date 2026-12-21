# Principios técnicos

- Arquitectura monolítica estándar en Django sobre Python, utilizando MySQL como base de datos relacional para respetar y reutilizar la estructura existente de configuración, citas y vacaciones.
- Validación estricta en la capa de negocio (servicios o modelos de Django) para la regla de solapamiento de turnos, considerando el descanso activo según la modalidad.
- Cobertura de pruebas obligatoria mediante pytest para validaciones unitarias e integración de la lógica de huecos, y Selenium para la automatización E2E del panel en `/panel-psicologa`.
- Protección de datos personales: los datos de pacientes (nombre y teléfono) almacenados en las citas se protegen mediante el control de acceso estricto del panel privado (`/panel-psicologa`) que requiere sesión iniciada (`/acceso-psicologa`). El PO marcará como sensibles las stories que involucren estos datos.

# Decisiones

- Se utilizará la autenticación estándar de Django ajustada al usuario de desarrollo bajo `/acceso-psicologa`.
- Se implementarán pruebas unitarias y de integración con pytest para el cálculo de huecos, solapamientos con descanso y vistas del panel.
- Se realizarán pruebas E2E con Selenium para los flujos principales del panel de la psicóloga.
- Se utilizarán fixtures en pytest para simular y respetar la estructura de datos existente en MySQL.
- Riesgo técnico: el impacto en rendimiento por recálculo masivo de huecos semanales al cambiar parámetros de duración o descanso se mitigará optimizando las consultas SQL y validando rangos en la capa de servicio (Dueño: TA).

# Preguntas abiertas y riesgos

- ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)