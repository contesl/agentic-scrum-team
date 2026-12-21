# Principios técnicos
- Código limpio, mantenible y verificado estrictamente con Python 3.13 y `ruff`.
- Arquitectura simple basada en un framework web liviano de un solo archivo de arranque.
- Calidad respaldada por `pytest` con un objetivo de cobertura mínima del 80% y uso de bases de datos en memoria para pruebas aisladas.
- Rendimiento óptimo en el ordenamiento y filtrado de tareas vencidas, del día y futuras.

# Decisiones
- Utilizar SQLite para la persistencia local y una base en memoria para la ejecución de pruebas.
- Incorporar validaciones estrictas de fechas y estados de tareas para asegurar una experiencia de usuario clara y sin demoras.
- Mantener la solución sin servicios externos, corriendo íntegramente en la máquina de desarrollo.

# Preguntas abiertas y riesgos
- Riesgo: Definir el framework web exacto (por ejemplo, Flask o FastAPI) para ajustarse al formato de un solo archivo de arranque.
- Pregunta: ¿Se requerirá algún manejo especial de zonas horarias para las fechas de vencimiento de las tareas?