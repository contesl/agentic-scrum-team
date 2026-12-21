# Principios técnicos
- Arquitectura basada en Python con Django y MySQL, respetando y leyendo los datos existentes de configuración, citas y vacaciones de la versión anterior.
- Separación estricta de responsabilidades utilizando vistas de Django y formularios robustos para la validación de turnos, duraciones, descansos y reglas de solapamiento.
- Protección de datos personales (nombre, teléfono, email de los pacientes almacenados en las citas): acceso restringido exclusivamente al panel privado bajo `/panel-psicologa` con autenticación obligatoria en `/acceso-psicologa`, y cifrado en tránsito mediante HTTPS. El PO deberá marcar como sensibles las user stories que gestionen estos datos personales.
- Estándares de testing:
  1. Pruebas unitarias (`pytest`): Cobertura mínima del 80% en lógica de negocio (cálculo de huecos, validación de turnos y solapamiento de citas con descanso).
  2. Pruebas de integración (`pytest`): Validación de consultas y transacciones con MySQL, asegurando compatibilidad con los datos previos.
  3. Pruebas End-to-End (`Selenium`): Casos automatizados para los flujos críticos (configuración semanal, modo vacaciones, gestión de citas).
  4. Fixtures y evidencias: Datos de prueba predecibles para escenarios límite y generación obligatoria de reportes de ejecución.

# Decisiones
- Se adoptan los estándares de testing propuestos por el QE (cobertura del 80%, pytest, Selenium y evidencias de ejecución).

# Preguntas abiertas y riesgos
- P1: ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? (Dueño: PO)
- P2: ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? (Dueño: PO)
- P3: ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? (Dueño: PO)
- Riesgo técnico: El cálculo dinámico del solapamiento sumando el tiempo de descanso activo sobre citas existentes y nuevas puede generar sobrecarga en consultas si no se indexan correctamente los campos de fecha, hora y modalidad en MySQL.