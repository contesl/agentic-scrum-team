# Modelo de datos: mapeo a OWASP

No hay datos en el tablero ni en las actas. Las entidades viven en el documento `docs/seguridad-owasp.md`.

## Lista

| Campo | Regla |
|---|---|
| Nombre | El oficial, en inglés |
| Fuente | Enlace a la página oficial |
| Fecha | Publicación (LLM y agentes) o de consulta (MCP, que no declara fecha) |
| Versión | Solo si la fuente la declara; si no, "sin versión declarada" |
| Riesgos | Exactamente 10, con IDs sin repetir |

## Fila de mapeo

| Columna | Regla |
|---|---|
| ID y riesgo | ID oficial (`LLM01`, `ASI01`, `MCP01`) y nombre oficial en inglés, con la traducción |
| Cómo se presenta acá | Texto; si es "No aplica", el motivo |
| Controles | Texto: código, configuración, decisión humana o documento |
| Evidencia | Rutas de archivos entre comillas invertidas; obligatoria salvo "No aplica" |
| Tipo de evidencia | `prueba automática`, `documento` o ambas |
| Estado | Cubierto, Parcial, No cubierto o No aplica en este alcance |
| Residual | Texto simple; para Parcial y No cubierto, con el id de su fila en el registro de riesgos |

## Reglas entre entidades

- "Cubierto" exige evidencia que existe; si es solo un documento, el tipo lo dice.
- "No aplica en este alcance" exige motivo y condición que lo reactivaría.
- Cada "Parcial" o "No cubierto" tiene una fila `R-nn` en `docs/registro-de-riesgos.md`.
