# Gobierno de IA: mapeo a NIST AI RMF y consideraciones del EU AI Act

Versión 1.0, 24/12/2026. Alcance: el sistema de este repositorio (primer kit, hasta el Sprint Planning).

## Qué es y qué no es este documento

- **Es** una autoevaluación: relaciona las prácticas del proyecto con las categorías del
  [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) (NIST AI 100-1, enero de
  2023, de uso voluntario). Cada fila cita evidencia que se puede abrir en el repositorio, y la prueba
  `tests/test_gobierno_ia.py` comprueba que lo citado existe. Las brechas están a la vista.
- **No es** una certificación, una auditoría ni asesoramiento legal.
- NIST informa en su sitio que el AI RMF 1.0 está en revisión. Este mapeo es contra la versión 1.0 y
  se vuelve a revisar cuando salga la nueva.
- El sistema es un ejercicio de aprendizaje con datos de prueba inventados. No toma decisiones sobre
  personas.

## Cómo leer la matriz

La columna **Estado** usa cuatro valores:

- **Cubierto**: hay una práctica y evidencia para el alcance actual.
- **Parcial**: hay una práctica, pero incompleta o con un límite declarado.
- **Brecha**: no hay práctica todavía. Queda en la lista de abajo como trabajo futuro.
- **No aplica**: la categoría no corresponde a un proyecto individual.

Las categorías y subcategorías están resumidas con palabras propias. El texto oficial está en el
documento de NIST. La evidencia con comandos usa la forma `equipo <comando>`, que corresponde a
`uv run python -m equipo <comando>`.

## Matriz

| Categoría | Qué pide (resumen) | Práctica del proyecto | Evidencia | Estado |
|---|---|---|---|---|
| GOVERN 1 | Políticas, procesos y prácticas para mapear, medir y gestionar riesgos de IA | Constitución con principios, versionado semántico y reglas de enmienda; cada plan se verifica contra ella | `.specify/memory/constitution.md`, `docs/diseno.md` | Cubierto |
| GOVERN 1.1 | Requisitos legales y regulatorios entendidos y documentados | Este documento recoge las consideraciones del EU AI Act; no hubo revisión legal | `docs/gobierno-ia.md` | Parcial |
| GOVERN 1.6 | Inventario de sistemas de IA | Cada agente, su rol y sus herramientas están declarados; el modelo y el proveedor quedan en cada acta | `config/equipo.yaml`, `roles/*/agente.yaml` | Parcial |
| GOVERN 2 | Responsabilidades y líneas de comunicación claras | Esquema human in the lead: la persona es responsable del resultado; los permisos por rol los impone el servidor del tablero | `docs/diseno.md`, `tablero/reglas.py` | Cubierto |
| GOVERN 3 | Procesos de diversidad e inclusión de la fuerza laboral | Proyecto individual, sin fuerza laboral | — | No aplica |
| GOVERN 4 | Cultura que considera y comunica el riesgo de IA | Los límites se declaran en el README y cada debilidad detectada se registra con su estado | `README.md`, `docs/debilidades-agentes.md` | Cubierto |
| GOVERN 5 | Interacción sólida con los actores de IA relevantes | Sin usuarios ni interesados externos: el equipo no llega a Review ni Demo | — | Brecha |
| GOVERN 6 | Riesgos de software y datos de terceros | Proveedor de modelo elegido en `.env`, solo planes gratuitos y datos de prueba; dependencias fijadas; CI en máquina limpia. Riesgo conocido: un plan gratuito puede usar los prompts para mejorar su producto | `.env.example`, `uv.lock`, `.github/workflows/ci.yml` | Parcial |
| MAP 1 | Contexto establecido y entendido | Contexto, alcance y límites escritos antes del código | `.specify/memory/constitution.md`, `README.md` | Cubierto |
| MAP 2 | Categorización del sistema | Autoclasificación en este documento, sin revisión externa | `docs/gobierno-ia.md` | Parcial |
| MAP 3 | Capacidades, uso previsto y costos comparados con referencias | Cada corrida se compara con una base propia; no hay referencia externa | `docs/informe-validacion.md` | Parcial |
| MAP 4 | Riesgos y beneficios de todos los componentes, incluidos los de terceros | Cada debilidad se clasifica por causa (instrucciones, agenda, motor o límite del modelo); no hay inventario formal de riesgos de terceros | `docs/debilidades-agentes.md` | Parcial |
| MAP 5 | Impactos en personas, grupos y sociedad caracterizados | Sin impacto previsto por diseño (datos inventados, sala limpia); no se caracterizó formalmente | `tests/test_sala_limpia.py` | Parcial |
| MEASURE 1 | Métodos y métricas apropiados, identificados y aplicados | Ocho métricas calculadas solo desde las actas, sin modelo, repetibles | `validacion/metricas.py`, `equipo medir` | Cubierto |
| MEASURE 2.1 | Conjuntos de prueba, métricas y herramientas documentados | Metodología y resultados escritos; pruebas automáticas con modelo falso | `docs/informe-validacion.md`, `tests/test_cadena_punta_a_punta.py` | Cubierto |
| MEASURE 2.5 | El sistema es válido y confiable | Pocas corridas y un solo modelo; una métrica oscila entre corridas por variación del modelo. Se declara como límite | `docs/informe-validacion.md` | Parcial |
| MEASURE 2.7 | Seguridad y resiliencia evaluadas | Una prueba de escala propia (23/12/2026, modelo simulado) mostró que, con un tablero compartido, la identidad del agente se puede falsificar y no se aísla un equipo de otro. Aún no se corrigió | — | Brecha |
| MEASURE 2.8 | Riesgos de transparencia y rendición de cuentas examinados | Cada ceremonia deja un acta legible y estructurada: quién dijo qué y qué cambió en el tablero | `ceremonia/acta.py`, `actas/LEEME.md` | Cubierto |
| MEASURE 2.10 | Riesgo de privacidad examinado | Sin datos personales por diseño; secretos solo en `.env`; las actas no deben contenerlos | `tests/test_sala_limpia.py`, `.env.example` | Parcial |
| MEASURE 2.11 | Sesgo y equidad evaluados | No se evaluaron | — | Brecha |
| MEASURE 3 | Mecanismos para seguir los riesgos en el tiempo | Registro de debilidades con estado, métrica y meta; registro de cambios de código con causa demostrada | `docs/debilidades-agentes.md`, `docs/cambios-validacion.md` | Cubierto |
| MEASURE 4 | Se recoge y evalúa la eficacia de la medición | La spec 006 reemplazó dos métricas que no distinguían por otras que sí | `docs/informe-validacion.md`, `tests/test_debilidades_doc.py` | Cubierto |
| MANAGE 1 | Riesgos priorizados, tratados y gestionados | Ante una falla se corrige primero la especificación del agente y solo después el código, con la causa demostrada y la métrica registrada | `.specify/memory/constitution.md`, `docs/cambios-validacion.md` | Cubierto |
| MANAGE 2 | Estrategias para maximizar beneficios y minimizar impactos, incluida la desactivación | Se puede detener o descartar una cadena; hay límites de turnos y de fallos seguidos; el SM no avanza a Sprint Planning sin superar la compuerta | `equipo detener`, `equipo cadena`, `ceremonias/cadena.yaml`, `ceremonia/compuerta.py` | Cubierto |
| MANAGE 3 | Riesgos y beneficios de terceros gestionados | Se puede cambiar de proveedor de modelo en `.env` sin tocar código | `agente/proveedores.py` | Parcial |
| MANAGE 4 | Tratamiento de riesgos: monitoreo, mejora continua y comunicación de incidentes | Log por agente, actas y reanudación de cadenas cortadas; ciclos de mejora medidos (specs 005 y 006). Sin despliegue ni usuarios a quienes comunicar incidentes | `agente/registro.py`, `docs/informe-validacion.md` | Parcial |

## Brechas hacia un modelo empresarial

Lo que falta para usar un sistema así en una organización, en el orden en que se prevé trabajarlo:

| Brecha | Categorías | Trabajo previsto |
|---|---|---|
| Identidad de cada agente falsificable y sin aislamiento entre equipos | MEASURE 2.7, GOVERN 2 | Identidad por agente con credenciales y tablero con identificador de equipo |
| Sin aprobaciones humanas intermedias: la persona dirige al inicio y revisa al final | GOVERN 2 | Puertas de aprobación configurables en los pasos críticos |
| Sin observabilidad ni registro a prueba de manipulación | MANAGE 4, MEASURE 2.8 | Trazas y métricas operativas; registro de auditoría protegido |
| Sin evaluación de sesgo ni de impactos | MEASURE 2.11, MAP 5 | Evaluación cuando el sistema toque datos o decisiones sobre personas |
| Sin interesados externos | GOVERN 5 | Review y Demo con stakeholders (segundo kit) |
| Sin revisión legal | GOVERN 1.1 | A cargo de la organización que lo despliegue |

## EU AI Act

El EU AI Act (Reglamento (UE) 2024/1689) clasifica los sistemas según su **uso**, no según la tecnología.

- **Este sistema, tal como está**, prepara un sprint con datos de prueba inventados y no decide
  nada sobre personas. No se hizo ninguna evaluación de conformidad y aquí no se afirma ninguna.
- **Si una organización lo usara** para decisiones sobre personas (por ejemplo, selección o gestión
  de personal), pasaría a ser un uso de alto riesgo y requeriría evaluación con su área legal.
- **Puntos de contacto**, como práctica de diseño y no como cumplimiento: gestión de riesgos
  (MANAGE y MEASURE), registro de eventos (actas y logs), supervisión humana (human in the lead, con
  la brecha de aprobaciones intermedias), exactitud y robustez (las métricas) y documentación técnica
  (`docs/`).
- **Calendario:** según el Digital Omnibus on AI, adoptado en 2026, las obligaciones de alto riesgo
  se aplazaron al 2 de diciembre de 2027 para los sistemas del Anexo III y al 2 de agosto de 2028
  para la IA integrada en productos regulados (Anexo I). Las de transparencia siguen un calendario
  distinto. Conviene confirmar fechas y alcance en las fuentes oficiales de la Comisión Europea y
  EUR-Lex antes de decidir nada.

## Siguiente paso posible

El NIST AI 600-1 (perfil para IA generativa, julio de 2024) añade riesgos propios de la IA generativa,
como la confabulación, con acciones sugeridas. Este documento no lo recorre acción por acción; sería
el siguiente nivel de detalle.
