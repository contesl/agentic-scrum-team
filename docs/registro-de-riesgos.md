# Registro de riesgos

Versión 1.0, 24/12/2026. Riesgos de esta implementación, con su tratamiento. Complementa el
registro de debilidades de los agentes (`docs/debilidades-agentes.md`), que sigue el
comportamiento corrida por corrida. Escala: probabilidad e impacto en Baja, Media o Alta.

| Id | Riesgo | Origen (NIST AI 600-1) | Probabilidad | Impacto | Mitigación actual | Riesgo residual | Estado |
|---|---|---|---|---|---|---|---|
| R-01 | Un agente inventa una decisión o un requisito que no está en la Feature | Confabulación | Media | Media | Documento de fundamentos con preguntas con dueño; métricas M7 y M8; lectura de actas | Media | Abierto: trazabilidad del origen de cada decisión prevista |
| R-02 | Una cadena dice "terminada" con un resultado que no cuadra | Configuración humano-IA | Media | Alta | Compuerta del Scrum Master; resumen de la cadena con la evolución del backlog | Media | Abierto: detección de falla silenciosa prevista |
| R-03 | Un programa externo se hace pasar por un agente ante el tablero | Seguridad de la información | Baja en local | Alta | El tablero escucha solo en 127.0.0.1; cada agente prueba su identidad con una clave aleatoria generada al levantar el equipo y entregada solo a su proceso; el tablero deduce el agente de la clave (comparación en tiempo constante) y rechaza lo demás como "no autenticado", sin guardar la clave; la prueba del ataque del 23/12 y la de que ninguna clave llega a actas, logs ni salida (spec 008, `tablero/claves.py`, `tests/test_identidad.py`, `tests/test_claves_no_se_filtran.py`) | Baja | Tratado. Residual: otro programa del mismo usuario, en la misma computadora, que lea el entorno o la memoria de los procesos |
| R-04 | Texto malicioso en la Feature intenta cambiar el comportamiento de los agentes | Seguridad de la información | Baja | Media | Permisos por rol impuestos por el tablero; agendas fijas | Baja | Abierto: pruebas de inyección previstas |
| R-05 | Los datos cargados viajan a un proveedor que puede usarlos para mejorar su producto | Privacidad de datos | Alta con planes gratuitos | Baja con datos inventados | Solo datos inventados; Ollama local disponible; política de datos | Baja | Tratado |
| R-06 | Actas o historial alterados después de la corrida | Integridad de la información | Baja | Media | Actas en `.md` y `.json`; historial del tablero | Media | Abierto: historial encadenado previsto |
| R-07 | Cambios en el proveedor del modelo o en los SDK de A2A y MCP rompen el sistema | Cadena de valor | Media | Media | Dependencias fijadas en `uv.lock`; CI en máquina limpia; proveedor intercambiable | Baja | Tratado |
| R-08 | Una clave de API queda en un acta, un log o un commit | Seguridad de la información | Baja | Alta | Secretos solo en `.env`, que no se versiona; el registro oculta los secretos; prueba que busca la clave en las actas | Baja | Tratado |
| R-09 | Los agentes convergen siempre a la misma opinión | Sesgo y homogeneización | Media | Baja | Dos Devs con personalidades distintas; segunda ronda del planning poker (M6) | Baja | Tratado |
| R-10 | Se agota la cuota diaria del proveedor a mitad de la cadena | Cadena de valor | Alta | Baja | La cadena se corta y se continúa otro día sin perder lo hecho | Baja | Tratado |
| R-11 | Un agente reproduce texto de terceros en las stories | Propiedad intelectual | Baja | Baja | Las stories se escriben desde la Feature; revisión humana de las actas | Baja | Aceptado |

Cuando se cierra un riesgo abierto, se actualiza su fila y la matriz de `docs/gobierno-ia.md`.
