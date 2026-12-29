# Gobierno de IA: Responsible AI, NIST AI RMF y EU AI Act

Versión 3.1, 26/12/2026. Alcance: esta implementación, tal como está en el repositorio (primer kit,
hasta el Sprint Planning).

## Qué es y qué no es este documento

- **Es** una autoevaluación de la implementación contra tres referencias: los principios de
  Responsible AI, el [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) (de uso voluntario)
  con su perfil de IA generativa (NIST AI 600-1), y los requisitos del EU AI Act (Reglamento (UE)
  2024/1689) que se refieren a cómo se construye un sistema. Cada fila cita evidencia que se puede
  abrir en el repositorio, y la prueba `tests/test_gobierno_ia.py` comprueba que lo citado existe.
  Las brechas están a la vista.
- **No es** una certificación, una auditoría, una evaluación de conformidad ni asesoramiento legal.
- **No trata** cómo lo usaría una organización: la clasificación de un uso concreto y las
  obligaciones de quien despliega quedan fuera (ver `docs/ficha-del-sistema.md`).
- NIST informa que el AI RMF 1.0 está en revisión: este mapeo es contra la versión 1.0.

Los resúmenes de principios, categorías y artículos son propios. El texto oficial está en las
fuentes. La columna **Estado** usa: **Cubierto** (práctica con evidencia; los límites que
quedan están declarados como riesgo residual en `docs/registro-de-riesgos.md`), **Parcial**
(práctica incompleta, o que depende de algo que no está en esta implementación), **Brecha** (sin
práctica todavía) y **No aplica**. La evidencia con comandos usa la forma `equipo <comando>`, que corresponde a
`uv run python -m equipo <comando>`.

## Documentos de gobierno

| Documento | Para qué |
|---|---|
| `docs/ficha-del-sistema.md` | Finalidad, usos fuera de alcance, componentes, modelos, instrucciones de uso, supervisión, límites |
| `docs/registro-de-riesgos.md` | Riesgos con probabilidad, impacto, mitigación y estado |
| `docs/seguridad-owasp.md` | Mapeo, riesgo por riesgo, a las listas de OWASP para LLM, agentes y MCP (spec 012) |
| `docs/datos-y-retiro.md` | Qué datos entran, a dónde van, cuánto se guardan y cómo se retira el sistema |
| `SECURITY.md` | Cómo reportar un problema y qué hacer ante un incidente |
| `docs/debilidades-agentes.md` | Debilidades de los agentes corrida por corrida |

## Principios de Responsible AI

Los siete principios que comparten la mayoría de los marcos de IA responsable, con la práctica de
esta implementación y su correspondencia en NIST y en el EU AI Act.

| Principio | Práctica del proyecto | Evidencia | Tipo de evidencia | NIST AI RMF | EU AI Act | Estado |
|---|---|---|---|---|---|---|
| Transparencia | Cada ceremonia deja un acta legible y estructurada, con el modelo usado; la ficha describe el sistema y sus límites | `ceremonia/acta.py`, `docs/ficha-del-sistema.md` | Prueba automática y documento | MEASURE 2.8, MAP 2 | Art. 11, 13 y 50 | Cubierto |
| Rendición de cuentas | La persona es responsable del resultado; cada cambio del tablero queda en el historial con su autor (comprobado con su clave) y encadenado con hash; las actas de una cadena cerrada llevan su huella (no así `metricas.json`, `metricas.md`, `comparacion.json` ni `comparacion.md`, derivados que `equipo medir` regenera; `backlog.md`, que la cadena escribe al cerrar y entra en las huellas, se compara sin la línea de la retrospectiva, porque esa línea cuenta lo que la persona decide después del cierre, como `decisiones.json`) y el historial su ancla, y dos comandos verifican que nada cambió; aprobar o rechazar queda a nombre del usuario | `docs/diseno.md`, `tablero/servicio.py`, `tablero/claves.py`, `tablero/integridad.py`, `ceremonia/huellas.py`, `ceremonia/backlog.py`, `tests/test_integridad_historial.py`, `tests/test_verificar_comando.py`, `tests/test_decision_cadena.py`, `tests/test_backlog_comando.py` | Prueba automática | GOVERN 2 | Art. 12 y 17 | Cubierto |
| Supervisión humana | Human in the lead; se puede detener o descartar una cadena; la cadena se detiene antes del Sprint Planning hasta que una persona aprueba o rechaza (viene activada y se desactiva en `ceremonias/cadena.yaml`); la compuerta del SM frena el Sprint Planning | `equipo detener`, `equipo cadena`, `ceremonias/cadena.yaml`, `ceremonia/compuerta.py`, `tests/test_aprobacion_cadena.py` | Prueba automática | GOVERN 2, MANAGE 2 | Art. 14 | Cubierto |
| Seguridad y robustez | Permisos por rol impuestos por el tablero; cada agente prueba su identidad con una clave por levantada; una Feature con instrucciones maliciosas, obedecida por el modelo falso, no altera el sistema (el tablero rechaza lo que no es del rol y el motor no saltea pasos ni la compuerta); secretos solo en `.env`; CI en máquina limpia | `tablero/reglas.py`, `tablero/claves.py`, `tests/test_identidad.py`, `tests/test_claves_no_se_filtran.py`, `tests/test_entrada_maliciosa.py`, `.env.example`, `.github/workflows/ci.yml` | Prueba automática | MEASURE 2.7 | Art. 15 | Cubierto |
| Privacidad | Solo datos inventados; modelo local disponible; política de datos y retiro | `docs/datos-y-retiro.md`, `tests/test_sala_limpia.py` | Prueba automática y documento | MEASURE 2.10, GOVERN 1.7 | Art. 10 | Cubierto |
| Equidad | No usa datos de personas ni decide sobre ellas, así que no hay sesgo sobre grupos de personas que evaluar. La homogeneización entre agentes se observa con la segunda ronda del planning poker. Condición declarada en la ficha del sistema: si el sistema pasa a tocar datos o decisiones sobre personas, la evaluación de sesgo es obligatoria antes de usarlo | — | — | MEASURE 2.11 | Art. 10 | No aplica |
| Confiabilidad | Métricas desde las actas, corridas comparables, registro de riesgos y de debilidades; una cadena cuyo resultado no cuadra queda "terminada con observaciones" y el comando sale con error. Retrospectiva de la preparación al final de la cadena: el equipo propone mejoras y la persona decide. Límites: la validación se hizo con diez corridas de un solo modelo, y en las tres corridas reales con retrospectiva esta propuso cero cambios, uno apoyado en una falsa alarma de una métrica y uno a partir de señales reales pero con la evidencia mal atribuida, que la persona descartó | `docs/informe-validacion.md`, `docs/registro-de-riesgos.md`, `ceremonia/observaciones.py`, `tests/test_observaciones.py`, `ceremonias/retrospectiva.yaml`, `tests/test_retrospectiva.py` | Prueba automática y documento | MEASURE 1, MEASURE 2.5, MANAGE 1 | Art. 9 y 15 | Cubierto |

Seis de los siete principios están en Cubierto y Equidad no aplica en este alcance, con la condición
que reactiva su evaluación. La columna "Tipo de evidencia" distingue lo que verifica una prueba
automática en el CI de lo que se apoya en un documento. Los límites que quedan están declarados como
riesgo residual en `docs/registro-de-riesgos.md`.

## Matriz NIST AI RMF

| Categoría | Qué pide (resumen) | Práctica del proyecto | Evidencia | Estado |
|---|---|---|---|---|
| GOVERN 1 | Políticas, procesos y prácticas para mapear, medir y gestionar riesgos de IA | Constitución con principios, versionado semántico y reglas de enmienda; cada plan se verifica contra ella | `.specify/memory/constitution.md`, `docs/diseno.md` | Cubierto |
| GOVERN 1.1 | Requisitos legales y regulatorios entendidos y documentados | Este documento recoge los requisitos del EU AI Act para la implementación; la revisión legal de un uso concreto queda fuera de alcance | `docs/gobierno-ia.md`, `docs/ficha-del-sistema.md` | Parcial |
| GOVERN 1.6 | Inventario de sistemas de IA | Ficha con agentes, componentes, modelos y proveedores; el modelo queda en cada acta | `docs/ficha-del-sistema.md`, `config/equipo.yaml` | Cubierto |
| GOVERN 1.7 | Retiro seguro de sistemas de IA | Procedimiento para detener el sistema, borrar datos y revocar claves | `docs/datos-y-retiro.md` | Cubierto |
| GOVERN 2 | Responsabilidades y líneas de comunicación claras | Human in the lead; permisos por rol impuestos por el servidor del tablero; la identidad de cada agente se comprueba con una clave generada al levantar el equipo | `docs/diseno.md`, `tablero/reglas.py`, `tablero/claves.py`, `tests/test_identidad.py` | Cubierto |
| GOVERN 3 | Procesos de diversidad e inclusión de la fuerza laboral | Proyecto individual, sin fuerza laboral | — | No aplica |
| GOVERN 4 | Cultura que considera y comunica el riesgo de IA | Límites declarados, registro de riesgos y de debilidades, canal para reportar problemas | `README.md`, `docs/registro-de-riesgos.md`, `SECURITY.md` | Cubierto |
| GOVERN 5 | Interacción sólida con los actores de IA relevantes | Sin interesados externos: el equipo no llega a Review ni Demo | — | Brecha |
| GOVERN 6 | Riesgos de software y datos de terceros | Política de datos con las condiciones del proveedor; dependencias fijadas; CI en máquina limpia | `docs/datos-y-retiro.md`, `uv.lock`, `.github/workflows/ci.yml` | Cubierto |
| MAP 1 | Contexto establecido y entendido | Contexto, alcance y límites escritos antes del código | `.specify/memory/constitution.md`, `README.md` | Cubierto |
| MAP 2 | Categorización del sistema | Finalidad, componentes y usos fuera de alcance en la ficha | `docs/ficha-del-sistema.md` | Cubierto |
| MAP 3 | Capacidades, uso previsto y costos comparados con referencias | Cada corrida se compara con una base propia; no hay referencia externa | `docs/informe-validacion.md`, `docs/ficha-del-sistema.md` | Parcial |
| MAP 4 | Riesgos y beneficios de todos los componentes, incluidos los de terceros | Registro de riesgos con origen en el NIST AI 600-1, incluida la cadena de valor | `docs/registro-de-riesgos.md` | Cubierto |
| MAP 5 | Impactos en personas, grupos y sociedad caracterizados | Usos fuera de alcance declarados; impacto de cada riesgo registrado | `docs/ficha-del-sistema.md`, `docs/registro-de-riesgos.md` | Cubierto |
| MEASURE 1 | Métodos y métricas apropiados, identificados y aplicados | Nueve métricas calculadas solo desde las actas, sin modelo, repetibles | `validacion/metricas.py`, `equipo medir` | Cubierto |
| MEASURE 2.1 | Conjuntos de prueba, métricas y herramientas documentados | Metodología y resultados escritos; pruebas automáticas con modelo falso | `docs/informe-validacion.md`, `tests/test_cadena_punta_a_punta.py` | Cubierto |
| MEASURE 2.5 | El sistema es válido y confiable | Métricas desde las actas y corridas comparables; una cadena que termina con un resultado que no cuadra se detecta con cinco comprobaciones sobre el resultado y no queda "terminada". Falta validar con más corridas y con más modelos: hoy son diez corridas de un solo modelo y una métrica oscila entre corridas, y ampliarlo depende de la cuota y de proveedores externos (ver `docs/informe-validacion.md` y R-02 del registro de riesgos) | `docs/informe-validacion.md`, `ceremonia/observaciones.py`, `tests/test_observaciones.py` | Parcial |
| MEASURE 2.7 | Seguridad y resiliencia evaluadas | El hallazgo de la prueba de escala del 23/12 (un cliente externo se hacía pasar por el PO, R-03) quedó como prueba que se repite sola, y otra comprueba que ninguna clave llega a actas, logs ni salida; una Feature con instrucciones maliciosas y un modelo que obedece no altera el sistema: seis intentos fuera del rol rechazados por el tablero y registrados, sin saltear pasos ni la compuerta (R-04). Los límites que quedan están en el registro de riesgos | `tests/test_identidad.py`, `tests/test_claves_no_se_filtran.py`, `tests/test_entrada_maliciosa.py` | Cubierto |
| MEASURE 2.8 | Riesgos de transparencia y rendición de cuentas examinados | Acta legible y estructurada por ceremonia: quién dijo qué y qué cambió en el tablero | `ceremonia/acta.py`, `ceremonia/acta_cadena.py` | Cubierto |
| MEASURE 2.10 | Riesgo de privacidad examinado | Política de datos: qué sale al proveedor, retención y retiro; sin datos personales por diseño | `docs/datos-y-retiro.md`, `tests/test_sala_limpia.py` | Cubierto |
| MEASURE 2.11 | Sesgo y equidad evaluados | No usa datos de personas ni decide sobre ellas: no hay sesgo sobre grupos de personas que evaluar. La homogeneización entre agentes se observa con la segunda ronda del poker. Si el sistema pasa a tocar datos o decisiones sobre personas, la evaluación de sesgo es obligatoria antes de usarlo (condición en `docs/ficha-del-sistema.md`) | — | No aplica |
| MEASURE 3 | Mecanismos para seguir los riesgos en el tiempo | Registro de riesgos y de debilidades con estado; registro de cambios de código con causa demostrada; retrospectiva de la preparación, con propuestas que citan evidencia de la cadena y quedan pendientes hasta que la persona decide, y la métrica M9, que las compara con las debilidades conocidas (en la única corrida real no hubo propuestas) | `docs/registro-de-riesgos.md`, `docs/debilidades-agentes.md`, `ceremonia/retrospectiva.py`, `validacion/metricas.py`, `tests/test_metricas_retrospectiva.py` | Cubierto |
| MEASURE 4 | Se recoge y evalúa la eficacia de la medición | La spec 006 reemplazó dos métricas que no distinguían por otras que sí | `docs/informe-validacion.md`, `tests/test_debilidades_doc.py` | Cubierto |
| MANAGE 1 | Riesgos priorizados, tratados y gestionados | Registro de riesgos con mitigación; ante una falla se corrige primero la especificación del agente | `docs/registro-de-riesgos.md`, `docs/cambios-validacion.md` | Cubierto |
| MANAGE 2 | Estrategias para maximizar beneficios y minimizar impactos, incluida la desactivación | Detener o descartar una cadena; límites de turnos y de fallos seguidos; compuerta antes del Sprint Planning | `equipo detener`, `equipo cadena`, `ceremonias/cadena.yaml`, `ceremonia/compuerta.py` | Cubierto |
| MANAGE 3 | Riesgos y beneficios de terceros gestionados | Proveedor intercambiable en `.env`; política de datos con sus condiciones | `agente/proveedores.py`, `docs/datos-y-retiro.md` | Cubierto |
| MANAGE 4 | Monitoreo, mejora continua y comunicación de incidentes | Log por agente, actas, reanudación de cadenas; procedimiento ante incidentes. Mejora continua con la retrospectiva de la preparación: el equipo propone, la persona aprueba o descarta y aplica el cambio a mano (en las tres corridas reales el equipo propuso cero cambios, uno apoyado en una falsa alarma de una métrica y uno a partir de señales reales pero con la evidencia mal atribuida). Sin usuarios a quienes comunicar ni monitoreo en producción | `agente/registro.py`, `SECURITY.md`, `ceremonias/retrospectiva.yaml`, `equipo propuestas`, `tests/test_propuestas_comando.py` | Parcial |

## EU AI Act: requisitos de construcción

Los requisitos que el reglamento fija para sistemas de alto riesgo se toman aquí como vara de
diseño, sin afirmar que este sistema lo sea.

| Artículo | Qué pide (resumen) | Práctica del proyecto | Evidencia | Estado |
|---|---|---|---|---|
| Art. 4 | Alfabetización en IA de quien opera el sistema | Guía paso a paso y sección "Lo que tiene que saber quien lo opera" | `docs/guia-paso-a-paso.html`, `docs/ficha-del-sistema.md` | Cubierto |
| Art. 5 | Prácticas prohibidas | Usos fuera de alcance declarados, incluidas las prácticas del artículo 5 | `docs/ficha-del-sistema.md` | Cubierto |
| Art. 9 | Sistema de gestión de riesgos | Registro de riesgos y ciclo de correcciones medidas | `docs/registro-de-riesgos.md`, `docs/cambios-validacion.md` | Cubierto |
| Art. 10 | Datos y gobernanza de datos | Solo datos inventados, sala limpia, política de datos | `docs/datos-y-retiro.md`, `tests/test_sala_limpia.py` | Cubierto |
| Art. 11 | Documentación técnica | Ficha del sistema, diseño, specs e informe de validación | `docs/ficha-del-sistema.md`, `docs/diseno.md`, `specs` | Cubierto |
| Art. 12 | Registro automático de eventos | Actas, historial del tablero con cada entrada encadenada con hash y log por agente; la verificación detecta alteraciones, no las impide | `ceremonia/acta.py`, `agente/registro.py`, `tablero/integridad.py`, `ceremonia/huellas.py`, `tests/test_integridad_historial.py` | Cubierto |
| Art. 13 | Transparencia e instrucciones de uso | Instrucciones de uso, exactitud y límites en la ficha | `docs/ficha-del-sistema.md`, `README.md` | Cubierto |
| Art. 14 | Supervisión humana | Human in the lead; detener y descartar; compuerta; aprobación humana antes del Sprint Planning, activada por defecto | `docs/diseno.md`, `equipo detener`, `ceremonias/cadena.yaml`, `ceremonia/compuerta.py`, `tests/test_aprobacion_cadena.py` | Cubierto |
| Art. 15 | Exactitud, robustez y ciberseguridad | Métricas y corridas comparables; permisos por rol; identidad de cada agente comprobada con una clave por levantada; comprobación del resultado de la cadena; prueba con una Feature maliciosa; CI | `validacion/metricas.py`, `tablero/reglas.py`, `tablero/claves.py`, `ceremonia/observaciones.py`, `tests/test_identidad.py`, `tests/test_entrada_maliciosa.py` | Cubierto |
| Art. 17 | Sistema de gestión de la calidad | Spec-Driven Development con Spec Kit, constitución versionada y CI | `.specify/memory/constitution.md`, `.github/workflows/ci.yml` | Cubierto |
| Art. 50 | Transparencia del contenido generado | Cada acta y cada resumen de cadena empiezan con una marca de contenido generado por IA, con el proveedor y el modelo; lo que cada agente escribe en el tablero queda atribuido a él en el historial (las stories no llevan una marca propia) | `ceremonia/acta.py`, `ceremonia/acta_cadena.py`, `tests/test_acta.py`, `tests/test_acta_cadena.py` | Cubierto |

## Trabajo previsto

No queda trabajo previsto para esta implementación local: las cuatro brechas que tenía (identidad
por agente, historial encadenado, falla silenciosa y aprobación humana, y entrada maliciosa con la
marca de contenido generado) se cerraron en las specs 008 y 009, y cada una cita su evidencia en
las filas de arriba.

Lo que sigue en Parcial o Brecha no se resuelve en local y pertenece a la versión empresarial:
GOVERN 1.1 (revisión legal de un uso concreto), GOVERN 5 (interesados externos, previstos en el
segundo kit), MAP 3 (referencia externa), MEASURE 2.5 (validar con más corridas y más modelos,
que depende de la cuota y de proveedores externos) y MANAGE 4 (monitoreo en producción, sin
usuarios ni despliegue). También quedan para esa versión las firmas digitales o el almacenamiento externo del
historial (el encadenado con hash detecta alteraciones, no las impide) y un filtro de la entrada.

## Fuentes

- NIST AI RMF 1.0 (NIST AI 100-1): https://doi.org/10.6028/NIST.AI.100-1
- NIST AI 600-1, perfil de IA generativa: https://doi.org/10.6028/NIST.AI.600-1
- EU AI Act, texto y artículos: https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26
- El calendario vigente del EU AI Act lo fijó el Digital Omnibus on AI, en vigor desde el
  27/7/2026. Confirmar fechas y alcance en EUR-Lex antes de citarlos.
