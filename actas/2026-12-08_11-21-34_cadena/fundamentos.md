# Principios técnicos
- Arquitectura modular y desacoplada para garantizar escalabilidad y fácil mantenimiento.
- Cifrado de datos personales en tránsito y en reposo (AES-256 para almacenamiento y TLS 1.3 para transporte) para cumplir con normativas de privacidad.
- Trazabilidad y logging centralizado de eventos y accesos para auditoría de seguridad.

# Decisiones
- Se utilizará almacenamiento en base de datos relacional con encriptación a nivel de columna para los campos de datos personales (identificados por el PO para ser marcados como sensibles), aplicándose a US-1, US-2 y US-3.
- Autenticación y autorización basada en tokens JWT con control de acceso basado en roles (RBAC).
- Se validó la consistencia en el backend para el cálculo de rejillas semanales (US-1), la gestión transaccional concurrente y prevención de solapamientos con descansos para citas (US-3), así como el recálculo automático de disponibilidad ante periodos vacacionales (US-2).

# Preguntas abiertas y riesgos
- **Riesgo 1**: Latencia adicional por el cifrado/descifrado de datos personales en consultas frecuentes. (Dueño: TA)
- **Pregunta 1**: ¿Cuál será la política exacta de retención y purga de los datos personales almacenados? (Dueño: PO)