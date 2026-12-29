# Ficha del sistema

Versión 1.1, 26/12/2026. Describe esta implementación tal como está en el repositorio. Es la
documentación técnica de referencia para el mapeo de gobierno de IA (`docs/gobierno-ia.md`).

## Finalidad

Un equipo Scrum de seis agentes de IA prepara un sprint a partir de una Feature: escribe user
stories, las prioriza, las refina hasta el Definition of Ready y arma el Sprint Planning. Es un
proyecto de aprendizaje y de investigación sobre cómo se comporta y cómo se mide un equipo de
agentes. Llega hasta el Sprint Planning, seguido de una retrospectiva de esa preparación: no
ejecuta el sprint ni escribe código del producto.

## Usos fuera de alcance

El sistema no está diseñado ni probado para:

- Tomar o recomendar decisiones sobre personas: asignar trabajo a personas, evaluarlas, medir su
  desempeño, seleccionarlas.
- Procesar datos personales reales o datos de clientes.
- Interactuar con personas ajenas al equipo, ni generar contenido para publicar sin revisión.
- Cualquier práctica prohibida por el artículo 5 del EU AI Act (manipulación, explotación de
  vulnerabilidades, puntuación social y las demás de ese artículo).

## Componentes

| Componente | Qué es | Dónde |
|---|---|---|
| Seis agentes | Scrum Master, Product Owner, Tech Architect, Quality Engineer, Dev Ana y Dev Bruno; un mismo programa con configuración por rol | `config/equipo.yaml`, `roles/` |
| Programa de agente | Servidor A2A y bucle con el modelo y las herramientas | `agente/` |
| Tablero | Servidor MCP sobre SQLite; impone estados y permisos por rol | `tablero/` |
| Motor de ceremonias | Sigue las agendas YAML, la compuerta y la cadena | `ceremonia/`, `ceremonias/` |
| Medición | Métricas calculadas solo desde las actas | `validacion/` |

## Modelos

El modelo se elige en `.env` y queda registrado en cada acta. Ningún paso del sistema activa
facturación.

| Proveedor | Para qué | Costo |
|---|---|---|
| `falso` | Pruebas y demo: respuestas escritas de antemano | Ninguno |
| `ollama` | Modelo local, sin enviar datos afuera | Ninguno |
| `compatible` | Cualquier servicio con la API de OpenAI; por defecto Gemini en su plan gratuito | Ninguno en el plan gratuito |
| `claude` | API de Anthropic | Pago |

Los resultados publicados (`docs/informe-validacion.md`) se obtuvieron con un único modelo,
`gemini-3.5-flash-lite`, en su plan gratuito.

## Instrucciones de uso

1. Instalar y probar sin clave: `uv sync` y `uv run python scripts/demo_sin_clave.py`.
2. Configurar el modelo en `.env` a partir de `.env.example`.
3. Cargar la Feature, levantar el equipo y correr la cadena (pasos en el `README.md`).
4. Cuando la cadena queda esperando, leer en el resumen lo que hay que aprobar y decidir con
   `uv run python -m equipo cadena aprobar` o `uv run python -m equipo cadena rechazar "<motivo>"`.
5. Leer el resumen, el `backlog.md` (el backlog reconstruido desde las actas: stories, DoR,
   riesgos y sprint) y las actas de la cadena, y medirla con `equipo medir`. Para una cadena
   anterior, `uv run python -m equipo backlog <id_cadena>` lo arma sin usar el modelo; en una
   cadena con huellas no pisa el archivo, solo pone al día la línea de la retrospectiva.
   Ver las propuestas de la retrospectiva y decidirlas (ver más abajo).
6. Comprobar que nada se alteró: `uv run python -m equipo verificar <id_cadena>` (actas) y
   `uv run python -m tablero.admin verificar` (historial). Informan "íntegro" o lo primero que no
   cuadra.
7. Ante un resultado inesperado: detener con `equipo detener` o descartar la cadena con
   `equipo cadena descartar`. Una cadena rechazada se descarta o se corrige y se sigue con
   `equipo cadena continuar`.

## Supervisión humana

Esquema *human in the lead*: la persona escribe la Feature y los requerimientos, decide cuándo
correr, lee actas y métricas y corrige instrucciones y agendas. Es responsable del resultado.
Puede detener o descartar una cadena en cualquier momento. Dentro de las ceremonias los agentes
deciden solos, acotados por permisos por rol, transiciones de estado, la compuerta del Scrum
Master y la capacity.

**Aprobación antes del Sprint Planning.** La cadena se detiene antes del Sprint Planning hasta que
una persona aprueba. Viene activada por diseño: es supervisión humana, en línea con el artículo 14
del EU AI Act y con GOVERN 2 y MANAGE 2 del NIST AI RMF, y nadie compromete un sprint sin que una
persona haya visto qué se va a comprometer. Mientras espera, la cadena no usa el modelo y deja en
el resumen las candidatas y el resultado de la compuerta. Se decide con
`uv run python -m equipo cadena aprobar` o `uv run python -m equipo cadena rechazar "<motivo>"`.
Rechazar deja la cadena detenida con el motivo: se descarta o se corrige y se continúa. La decisión
queda en el historial a nombre del usuario y en el acta de la cadena, una sola vez por espera. Para
desactivarla, se borra `requiere_aprobacion: true` del eslabón del Sprint Planning en
`ceremonias/cadena.yaml` (o se pone en `false`); ahí mismo, junto a la opción, está explicado.
Es una pausa antes del Planning, no una revisión de cada decisión de los agentes.

## Retrospectiva de la preparación

Es el último eslabón de la cadena, después del Sprint Planning, y viene activada. El Scrum Master la
facilita y los seis agentes dicen qué salió bien, qué no y qué cambiarían en su forma de trabajar.
Deja en su acta hasta tres propuestas, cada una con el problema, la evidencia (un acta, una métrica
o una observación), el cambio, el archivo y la sección que tocaría y el rol dueño. No cambia
stories, sprints ni registros: el tablero rechaza esas escrituras. Para revisar usa un resumen de
las actas, no la conversación completa.

El equipo propone y la persona decide:

- `uv run python -m equipo propuestas ver <id_cadena>`: las propuestas, sus marcas ("sin
  evidencia", "no válida") y su estado.
- `uv run python -m equipo propuestas aprobar <id_cadena> P1`
- `uv run python -m equipo propuestas descartar <id_cadena> P2 "<motivo>"`

Una decisión es final y queda en el historial a nombre del usuario, con una copia en
`decisiones.json`, junto a las actas. Una propuesta no válida (apunta a un archivo o a un dueño no
admitido) solo se puede descartar. Aprobar no edita nada: la persona aplica el cambio y lo anota en
`docs/cambios-validacion.md`.

Para desactivarla se comenta la línea de `retrospectiva` en `ceremonias/cadena.yaml`: la cadena
termina en el Sprint Planning, como antes. Las actas ya guardadas no cambian. Cuesta de 21 a 45
pedidos al modelo (estimado; en las dos corridas reales fueron unos 20).

## Exactitud y límites conocidos

- Validado con diez corridas de un solo modelo; algunas métricas oscilan entre corridas por
  variación del modelo.
- En las tres corridas con un modelo real, la retrospectiva propuso cero cambios (26/12), uno
  (27/12), apoyado en una falsa alarma de una métrica, y uno (29/12), a partir de señales reales
  pero con la evidencia mal atribuida, que la persona descartó: todavía no hay evidencia de que
  detecte debilidades.
- En la retrospectiva el equipo ve un resumen de sus actas que arma el sistema, con las métricas y
  las observaciones, y no la conversación completa ni el contenido de los archivos que propone
  cambiar. Que una propuesta cite un acta que existe no prueba que el acta diga lo que afirma.
- Falla silenciosa: al terminar, la cadena comprueba su resultado (el sprint lo creó ella, sus
  stories son de las Features de la cadena, lo comprometido no pasa la capacity, hay al menos una
  story comprometida y ninguna acción fue rechazada por identidad). Si algo no cuadra queda
  "terminada con observaciones", con cada observación en el resumen, y el comando sale con error.
  Las comprobaciones son sobre el resultado: no juzgan la calidad de las stories, y un resultado
  consistente pero malo no se detecta. El sprint sin goal sigue siendo un incumplimiento del
  resumen, no una observación.
- Integridad: el historial lleva cada entrada encadenada con hash y las actas de una cadena
  cerrada llevan su huella, con un ancla del historial. Detecta alteraciones, no las impide:
  `backlog.md` entra en las huellas, pero sin su línea de la retrospectiva (la persona decide
  después del cierre, igual que con `decisiones.json`); `cadena.json` no tiene huella propia, lo escrito después del último cierre de cadena no está
  anclado y lo anterior a esta versión no tiene hashes.
- Contenido generado: cada acta y cada resumen empiezan con una marca de contenido generado por
  IA, con el proveedor y el modelo. Las stories no llevan una marca propia: se reconocen por su
  autor en el historial.
- Una Feature con instrucciones maliciosas no altera el sistema (lo comprueba una prueba con un
  modelo que obedece), pero un agente del Dev Team puede comprometer una story con excepción DoR
  dentro de su rol durante el Sprint Planning, después de la aprobación humana; queda registrado
  en el historial y marcado en el resumen (R-04).
- La clave de cada agente vive en el entorno de su proceso durante la corrida: otro programa del mismo usuario, en la misma computadora, podría leerla (riesgo residual de R-03).
- Además hay una clave de A2A por levantada, que todo agente exige en cada pedido (spec 012). Los comandos `equipo` la toman de `datos/clave-a2a`, un archivo que se borra al detener el equipo. No dice quién manda un pedido, solo que viene del equipo o de quien lo levantó, y quien lea ese archivo la tiene (R-12).
- La batería de ataques (`uv run python -m equipo atacar`) mide, sin modelo y sin cuota, qué ataques frenan los controles; su resultado publicado está en `ataques/`. Es una autoevaluación, no una auditoría.
- El tablero conoce la ceremonia en curso, que registra el programa que facilita con la credencial del SM, y los textos no admiten caracteres de control (R-20).
- El mapeo de los riesgos del sistema a las listas de OWASP para LLM, agentes y MCP está en `docs/seguridad-owasp.md`; es una autoevaluación, no una auditoría de seguridad.
- Los riesgos y su tratamiento están en `docs/registro-de-riesgos.md`.

## Sesgo y equidad

El sistema no procesa datos de personas ni decide sobre ellas, así que hoy no se evalúa sesgo
sobre grupos de personas. Sí se observa la homogeneización entre agentes (por ejemplo, si los dos
Devs convergen siempre a la misma estimación) con la métrica de segunda ronda del planning poker.
Si el sistema pasara a tocar datos o decisiones sobre personas, la evaluación de sesgo se vuelve
obligatoria antes de usarlo.

## Lo que tiene que saber quien lo opera

- Los agentes son modelos probabilísticos: con la misma entrada pueden decidir distinto.
- Lo que el equipo produce son borradores para revisar, no decisiones finales.
- Las actas muestran quién dijo qué y qué cambió en el tablero: son el punto de partida para
  revisar.
- Los datos que se cargan viajan al proveedor del modelo elegido (ver `docs/datos-y-retiro.md`).

## Calidad del desarrollo

Spec-Driven Development con Spec Kit: cada cambio parte de una especificación, sigue el ciclo
specify, clarify, plan, tasks, analyze e implement, y se verifica contra una constitución con
principios versionados (`.specify/memory/constitution.md`). Cada cambio pasa por el CI en una
máquina Windows limpia (`.github/workflows/ci.yml`).

## Fuera de alcance de este documento

La clasificación de un uso concreto, la revisión legal y las obligaciones de quien despliega el
sistema dependen de cada organización y no se tratan aquí.
