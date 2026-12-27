# Principios técnicos
- Arquitectura basada en Django sobre Python y MySQL, manteniendo compatibilidad con la estructura de datos existente de la versión anterior.
- Separación de responsabilidades mediante vistas en Django y lógica de negocio encapsulada para el cálculo de huecos, validación de turnos y aplicación estricta de las reglas de solapamiento (incluyendo el descanso activo).
- Estrategia de pruebas obligatoria: pruebas unitarias y de integración con pytest para la lógica y persistencia, y pruebas E2E con Selenium para los flujos en `/panel-psicologa`. Toda ejecución dejará un registro de evidencia.
- Protección de datos personales: los datos de pacientes (nombre, teléfono, email) almacenados en las citas se protegen mediante el acceso restringido y autenticado al panel bajo `/panel-psicologa` tras iniciar sesión en `/acceso-psicologa`, garantizando que solo la psicóloga autorizada pueda consultarlos o gestionarlos. El PO marcará como sensibles las stories que traten estos datos.

# Decisiones
- (Ninguna decisión cerrada en esta sesión)

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)