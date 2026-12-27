# Principios técnicos
- Arquitectura monolítica modular basada en Django (Python) y base de datos MySQL, respetando estrictamente el esquema de datos y la persistencia de la versión anterior de la aplicación.
- Seguridad y privacidad de datos personales: los datos de pacientes (nombre, teléfono, email, notas internas) y de la psicóloga se almacenan exclusivamente en tablas protegidas dentro de la base de datos MySQL y solo son accesibles bajo la ruta protegida `/panel-psicologa` previa autenticación en `/acceso-psicologa`.
- Cobertura de pruebas obligatoria: pruebas unitarias e de integración con pytest para validar la lógica de negocio crítica (cálculo de huecos, solapamientos, descansos y validaciones de turnos) y pruebas E2E con Selenium para los flujos principales del panel.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE (unitarias para reglas de negocio y solapamientos, integración para persistencia en MySQL y E2E para flujos de la psicóloga en `/panel-psicologa`).

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)