# Investigación: mapeo a OWASP

## Decisiones

| # | Decisión | Razón | Alternativas descartadas |
|---|---|---|---|
| D1 | Un solo documento, `docs/seguridad-owasp.md`, con tres secciones | Una sola ruta para la vitrina y la prueba; misma forma que `gobierno-ia.md` | Un documento por lista: tres enlaces y tres pruebas |
| D2 | Cuatro estados: Cubierto, Parcial, No cubierto, No aplica en este alcance | Los pide la entrada; "Brecha" de `gobierno-ia.md` equivale a "No cubierto" y no se mezcla | Reusar "Brecha": confunde dos vocabularios |
| D3 | Los nombres se citan desde las páginas oficiales con enlace y fecha de consulta | Decisión de la persona; el botón de descarga 2026 enlaza al documento descargable de 2025 | Citar desde los documentos descargables |
| D4 | MCP Top 10 incluido, como documento vivo sin versión, con fecha de consulta | Decisión de la persona; el tablero es un servidor MCP | Excluirla |
| D5 | LLM08 se mapea con el nombre de 2026 y una nota sobre 2025 | Decisión de la persona; las fuentes no dicen si es renombre | Afirmar que es un renombre |
| D6 | La prueba nueva reutiliza el análisis de tablas de `tests/test_gobierno_ia.py` (lectura de filas bajo un encabezado, archivos citados entre comillas invertidas) | Mismo formato, poco código nuevo | Un analizador propio |
| D7 | Los huecos que se cierran con código siguen el orden de la constitución: prueba que demuestra la falla, cambio, fila en `docs/cambios-validacion.md` | Regla del proyecto | Corregir sin demostrar la causa |

## Fuentes (consultadas el 28/12/2026)

- LLM Top 10 2026: <https://genai.owasp.org/top-10-for-llm-applications-2026/> y <https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/> (publicación 3/8/2026).
- Agentic Top 10 2026: <https://genai.owasp.org/top-10-for-agentic-applications-2026/> (publicación 9/12/2025).
- MCP Top 10: <https://owasp.org/projects/mcp-top-10> y <https://github.com/owasp/www-project-mcp-top-10> (sin fecha ni versión).

Limitación: la lectura fue por resúmenes de las páginas, no por el texto literal de los documentos descargables ni de cada página de riesgo. Al escribir el documento, cada nombre se vuelve a copiar de la página oficial.

## Preguntas abiertas

Ninguna que bloquee el plan. Lo no verificado de cada hueco está en la tabla de [plan.md](plan.md).

## H1: recorrido de `aprobar` y `rechazar` (T002)

Un POST al agente llega a `crear_app` (`agente/servidor_a2a.py`), que no tiene middleware de credencial. `leer_pedido` toma la acción `cadena` de la metadata y solo comprueba que sea una de `ACCIONES_CADENA`. `procesar_con_ceremonias` (`ceremonia/facilitador.py`) la manda a `atender_cadena`, que llama a `aprobar_cadena` o `rechazar_cadena`. Esas funciones no preguntan quién escribe: buscan la cadena en espera (`buscar_esperando`), cambian su estado y reescriben el acta. `aprobar_cadena` además exige que los otros cinco agentes estén levantados antes de seguir.

## H1: resultado de la prueba (T004), 28/12/2026

`uv run pytest tests/test_a2a_sin_credencial.py` falla en las dos pruebas:

- **`rechazar` sin credencial: hueco demostrado.** El POST sin `Authorization` devuelve 200 con "Cadena rechazada: 2026-12-07_10-00-00_cadena (Intruso)...". La cadena en espera quedó cortada.
- **`aprobar` sin credencial: llega a la lógica de la cadena, pero no se completó.** Con solo el SM levantado, la respuesta fue el error de la aplicación "No están levantados: Tech Architect (ta), Quality Engineer (qe), Product Owner (po), Dev Ana (dev-ana), Dev Bruno (dev-bruno)". Es decir, no hubo rechazo por credencial y el pedido pasó la búsqueda de la cadena en espera. **No demostré que aprobar sin credencial reanude una cadena**, porque esa prueba necesita los seis agentes levantados; existe una prueba equivalente con el SM completo (`tests/test_cadena_comando.py::test_rechazar_continuar_y_aprobar_con_el_sm`), que usa `enviar`, el cliente del proyecto, que tampoco manda credencial.
