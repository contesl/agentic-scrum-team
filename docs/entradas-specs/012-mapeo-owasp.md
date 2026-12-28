# Entrada de la spec 012: mapeo a OWASP (LLM y agentes)

## Para qué

Sumar a la matriz de gobierno (Responsible AI, NIST AI RMF y EU AI Act) el mapeo a las listas de riesgos de seguridad de OWASP para aplicaciones con modelos de lenguaje y para sistemas de agentes. Es lo que distingue al proyecto: un equipo de agentes que no solo dice seguir marcos de gobierno, sino que muestra, riesgo por riesgo, qué control lo trata, con qué evidencia y qué queda abierto.

Es una **autoevaluación**, no una certificación ni una auditoría de seguridad. Mismo lenguaje que `docs/gobierno-ia.md`: "mapeado a", "autoevaluación"; nunca "cumple" ni "certificado". No es asesoramiento legal.

## Qué listas

1. **OWASP Top 10 for LLM Applications 2026** (LLM01 a LLM10), publicada en agosto de 2026.
2. **OWASP Top 10 for Agentic Applications 2026** (ASI01 a ASI10), publicada el 9 de diciembre de 2025 por la Agentic Security Initiative. Es la que más pesa: el sistema es un equipo de agentes que actúan, no un modelo que solo responde.
3. **OWASP MCP Top 10**: evaluar si se incluye. El tablero es un servidor MCP, así que la capa de protocolo aplica. Si se incluye, con el mismo formato.

**Antes de mapear**, tomar los nombres exactos, la numeración y la versión de las fuentes oficiales de OWASP (genai.owasp.org y sus documentos descargables), y citar en el documento la versión y la fecha de cada lista. No mapear con nombres de memoria ni de resúmenes de terceros. Referencia preliminar, a confirmar:

- LLM 2026, en orden: prompt injection; divulgación de información sensible; agencia excesiva; cadena de suministro; envenenamiento de datos y del modelo; consumo sin límites; desinformación; exposición de contexto oculto; debilidades de vectores y embeddings; manejo inadecuado de la salida.
- Agentes 2026: ASI01 secuestro del objetivo del agente; ASI02 uso indebido y explotación de herramientas; ASI03 abuso de identidad y privilegios; ASI04 vulnerabilidades de la cadena de suministro agéntica; ASI05 ejecución de código inesperada; ASI06 envenenamiento de memoria y contexto; ASI07 comunicación insegura entre agentes; ASI08 fallas en cascada; ASI09 explotación de la confianza entre persona y agente; ASI10 agentes fuera de control.

## Qué se entrega

### Historia 1: documento de mapeo

`docs/seguridad-owasp.md` (o el nombre que decida el plan), con una tabla por lista y una fila por riesgo:

| Columna | Contenido |
|---|---|
| ID y riesgo | Nombre oficial, en inglés, y su traducción |
| Cómo se presenta acá | Qué forma toma el riesgo en este sistema (seis agentes, tablero MCP, A2A, ceremonias), o por qué no aplica |
| Controles | Qué lo trata: código, configuración, decisión humana, documento |
| Evidencia | Archivo de prueba o documento concreto |
| Tipo de evidencia | prueba automática / documento (igual que en `gobierno-ia.md`) |
| Estado | Cubierto / Parcial / No cubierto / No aplica en este alcance |
| Residual | Lo que queda abierto, dicho en simple |

Reglas:
- "Cubierto" solo con evidencia que exista; si la evidencia es solo un documento, decirlo.
- "No aplica en este alcance" con el motivo y la condición que lo reactivaría (por ejemplo, si se agrega RAG).
- Los huecos quedan a la vista, no se esconden. Cada "Parcial" o "No cubierto" tiene su fila en `docs/registro-de-riesgos.md`.
- Enlace cruzado con `docs/gobierno-ia.md` y `docs/registro-de-riesgos.md`, sin duplicar sus tablas.

Evidencia ya disponible (a verificar, no a dar por hecha):
- Prompt injection / secuestro del objetivo: Feature maliciosa rechazada por el tablero (R-04, `tests/test_entrada_maliciosa.py`).
- Agencia excesiva / uso indebido de herramientas: permisos por rol impuestos por el tablero, retrospectiva de solo lectura, tope de stories por corrida, aprobación humana antes del Sprint Planning.
- Identidad y privilegios: clave por agente generada al levantar el equipo (spec 008, `tests/test_identidad.py`).
- Información sensible: las claves no se filtran (`tests/test_claves_no_se_filtran.py`), `docs/datos-y-retiro.md`, marca de stories sensibles.
- Integridad / memoria y contexto: historial encadenado con hash, huellas de las actas, `equipo verificar` (spec 009).
- Cadena de suministro: `uv.lock` e instalación con `--locked` en el CI.
- Confianza excesiva / desinformación: marca "Contenido generado por IA", compuerta, aprobación humana y decisión sobre las propuestas de la retrospectiva.
- Fallas en cascada: detección de falla silenciosa (`terminada_con_observaciones`), `cadena iniciar` se niega con el tablero usado.

Candidatos a hueco, para evaluar en el plan (hipótesis, no conclusiones):
- Comunicación entre agentes (ASI07): ¿los mensajes A2A entre agentes están autenticados, o solo las llamadas al tablero?
- Consumo sin límites (LLM): ¿hay tope de pedidos al modelo por corrida, o solo el de la cuota del proveedor?
- Exposición de contexto oculto: ¿las instrucciones de rol y las agendas podrían filtrarse en las actas? ¿Importa, si son públicas?
- Manejo de la salida: ¿el tablero valida todo lo que escribe un agente (tipos, longitudes, campos)?
- Ejecución de código (ASI05) y vectores (LLM): probablemente "No aplica"; justificarlo.

### Historia 2: cerrar los huecos chicos

Si un hueco se cierra con poco código (una validación, un tope, un control de autenticación), se cierra en esta spec, con su prueba con el proveedor falso y su fila en `docs/cambios-validacion.md`. Si es grande, queda como residual declarado y en el registro de riesgos. El plan decide cuáles; la persona aprueba la lista antes de implementar.

### Historia 3: prueba de coherencia

Una prueba (como `tests/test_gobierno_ia.py`) que compruebe:
- que cada lista tenga sus diez IDs, sin faltantes ni repetidos;
- que cada fila tenga estado válido y, si no es "No aplica", evidencia;
- que cada archivo de evidencia citado exista;
- que el documento no use "cumple" ni "certificado";
- que la versión y la fecha de cada lista estén citadas.

### Historia 4: vitrina y README

- Llenar el lugar previsto en la vitrina (`<!-- lugar previsto: entregables de la spec 012 -->`) con el enlace al documento de mapeo.
- Sumar OWASP al párrafo "Gobierno por diseño para agentes de IA", sin agrandarlo: algo como "mapeados a Responsible AI, al NIST AI RMF, al EU AI Act y a las listas de riesgos de OWASP para LLM y agentes".
- Ajustar `tests/test_vitrina.py`, que hoy prohíbe mencionar OWASP.
- Actualizar `docs/ficha-del-sistema.md` y CLAUDE.md donde corresponda.

## Fuera de alcance

- Pentest, auditoría externa o certificación.
- Traducir el documento al inglés (va en la última tarea).
- Cambiar el modelo o gastar cuota: todo se comprueba con el proveedor falso, las pruebas y las cadenas publicadas.

## Criterios de éxito

- Las dos listas (y la de MCP, si se incluye) mapeadas completas, con nombres y versión oficiales citados.
- Cada "Cubierto" con evidencia que existe; cada hueco a la vista y en el registro de riesgos.
- La prueba de coherencia y la suite completa en verde; la demo con DEMO OK.
- La vitrina enlaza al mapeo y el párrafo de gobierno lo menciona.
