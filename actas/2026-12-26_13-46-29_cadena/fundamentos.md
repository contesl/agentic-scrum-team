# Principios técnicos
- Arquitectura monolítica modular basada en Django (Python) y base de datos MySQL, respetando estrictamente el esquema de datos y la persistencia de la versión anterior de la aplicación.
- Seguridad y privacidad de datos personales: los datos de pacientes (nombre, teléfono, email, notas internas) y de la psicóloga se almacenan exclusivamente en tablas protegidas dentro de la base de datos MySQL y solo son accesibles bajo la ruta protegida `/panel-psicologa` previa autenticación en `/acceso-psicologa`.
- Cobertura de pruebas obligatoria: pruebas unitarias e de integración con pytest para validar la lógica de negocio crítica (cálculo de huecos, solapamientos, descansos y validaciones de turnos) y pruebas E2E con Selenium para los flujos principales del panel.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE (unitarias para reglas de negocio y solapamientos, integración para persistencia en MySQL y E2E para flujos de la psicóloga en `/panel-psicologa`).
- P1: El modo vacaciones detiene las reservas de pacientes pero no impide que la psicóloga cree citas a mano en el panel, ya que ella puede tener excepciones o acuerdos directos.
- P2: Una cita creada a mano queda directamente en estado "confirmada", dado que la psicóloga la está registrando tras acordarla directamente.
- P3: Las citas ya agendadas que queden fuera de la nueva disponibilidad o dentro de un periodo de vacaciones no se eliminan automáticamente, pero la psicóloga recibe una advertencia para que pueda revisarlas y gestionarlas manualmente.

# Preguntas abiertas y riesgos
*(No hay preguntas abiertas pendientes)*