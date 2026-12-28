# Contrato: formato de `docs/seguridad-owasp.md`

Lo que `tests/test_seguridad_owasp.py` hace cumplir. Si el formato cambia, cambia este contrato y la prueba.

1. Tres secciones, una por lista, con una tabla cada una.
2. Cada tabla tiene los IDs `LLM01`..`LLM10`, `ASI01`..`ASI10` o `MCP01`..`MCP10`: diez, sin faltantes ni repetidos.
3. Nueve columnas, en este orden: ID y riesgo; Cómo se presenta acá; Controles; Control (duro, blando, duro y blando o "—"); Evidencia; Tipo de evidencia; ¿La prueba intenta el ataque? (sí, no o "—"); Estado; Residual.
4. Estado dentro de {Cubierto, Parcial, No cubierto, No aplica en este alcance}.
5. Cubierto y Parcial citan evidencia y tienen control; No cubierto no cita evidencia ni control; todo archivo citado entre comillas invertidas existe en el repositorio. Cubierto no admite un control solo blando. "Sí" en ¿La prueba intenta el ataque? exige una prueba automática que ejecute el ataque y compruebe el rechazo.
6. Todo "Parcial" o "No cubierto" nombra un `R-nn` que existe en `docs/registro-de-riesgos.md`.
7. El texto no contiene "cumple" ni "certificado" (ni variantes de la prueba de gobierno).
8. Cada lista cita su fecha y su enlace; las que declaran versión la citan; todas dicen "consultada el 28/12/2026".
9. Enlaza a `docs/gobierno-ia.md` y a `docs/registro-de-riesgos.md`.
