Backlog legible: que cualquiera que entre al repositorio pueda ver, con un clic y sin correr nada, cómo quedó cada story que preparó el equipo, en un documento cómodo de leer.

## Contexto y objetivo
Hoy el resultado del equipo está repartido. `resumen.md` lista las stories con título, estado y story points, sin descripción ni criterios de aceptación. Esos datos están en la tabla "Cambios en el tablero" de cada `acta.md`, como texto apretado en una celda, y repartidos entre varias ceremonias: la story se crea en el Story Writing y se edita en el Refinement. El tablero tiene la versión final, pero solo se ve con las herramientas de los agentes o abriendo la base, que no se publica. Para ver cómo quedó una story hay que reconstruirla leyendo varias actas.

**Objetivo:** un `backlog.md` por cadena con cada story tal como quedó, y una vitrina en el README que lleve con un clic a los entregables relevantes: no todo, solo lo que vale la pena ver.

**Decisión central:** el backlog se reconstruye **desde las actas** (`acta.json` de cada ceremonia, campo `cambios_tablero`), repasando en orden los cambios aceptados, y no desde la base del tablero. Así funciona para cualquier cadena, incluidas las ya publicadas en `actas/`, es determinista y no usa el modelo, igual que `equipo medir`.

Usuarios:
- Quien **visita el repositorio**, que quiere ver qué produjo el equipo sin instalar nada.
- El **usuario humano**, que quiere revisar el backlog de una corrida de un vistazo.

## Historia 1 (P1): backlog reconstruido desde las actas
Como usuario, quiero el estado final de cada story a partir de las actas de la cadena.

- Se recorren los `acta.json` de la cadena en orden y se aplican solo los cambios con resultado "aceptado": `crear_story`, `editar_story`, `estimar_story`, `cambiar_estado`, `registrar_dor`, `crear_registro`, la asignación al sprint y la creación del sprint.
- Los rechazos no cambian nada, pero se pueden contar por story.
- Si un acta falta o no se puede leer, el backlog lo dice y no inventa datos.

## Historia 2 (P1): `backlog.md` con una ficha legible por story
Como visitante, quiero leer cada story cómodamente.

- Arriba: la marca de contenido generado por IA (como en las actas), la Feature, el sprint con su goal y capacity, y una tabla resumen (story, título, estado, story points, prioridad, sprint) con enlace a cada ficha.
- Una ficha por story: título; historia de usuario; criterios de aceptación uno por línea, separando Dado, Cuando y Entonces cuando estén; story points; prioridad; estado; DoR, con los criterios cumplidos y las excepciones; sprint; riesgos, dependencias y action items registrados, y la ceremonia en que se creó y en que quedó Ready.
- Markdown simple que GitHub muestre bien, sin HTML.

## Historia 3 (P1): se genera solo y también a pedido
- Al cerrar cada cadena se escribe `backlog.md` junto a `resumen.md`. Entra en las huellas de integridad (spec 009) y se escribe con saltos de línea `\n`.
- `uv run python -m equipo backlog <id_cadena>` lo genera para cualquier cadena existente, incluida una publicada. Si la cadena ya tiene huellas, el comando no pisa su `backlog.md` y lo escribe aparte o avisa: lo decide el plan, sin romper la verificación.
- Se generan los `backlog.md` de las cinco cadenas publicadas en `actas/`.

## Historia 4 (P1): una vitrina en el README
Como visitante, quiero llegar con un clic a los entregables relevantes, sin recorrer carpetas.

- Nueva sección del README, "Vitrina", cerca del principio. No muestra todo: elige lo relevante y da una línea de qué es cada cosa.
- Entregables de la cadena de ejemplo:
  - el **backlog** (`backlog.md`): las stories tal como quedaron;
  - el **resumen** (`resumen.md`): el sprint, la compuerta y la aprobación;
  - un **acta** representativa, por ejemplo la del Backlog Refinement, para ver cómo conversa el equipo;
  - desde la spec 010, las **propuestas de la retrospectiva**.
- Entregables del proyecto:
  - la **matriz de gobierno** (`docs/gobierno-ia.md`) y la **ficha del sistema**;
  - el **informe de validación**;
  - el **CI** con su último resultado.
- Al pie, qué abrir después de una corrida propia y el comando `equipo backlog <id>`.
- La cadena de ejemplo va a ser la corrida real de la spec 010, cuando esté publicada en `actas/`. Hasta entonces, la última de las cinco publicadas.
- Una prueba comprueba que cada enlace de la vitrina apunta a un archivo que existe.

## Historia 5 (P1): presentar el proyecto como gobierno por diseño
Como quien evalúa el repositorio desde el gobierno de IA, quiero entender en segundos qué controles hay y cómo comprobarlos.

- Debajo del título del README, un párrafo "Gobierno por diseño para agentes de IA": un equipo de seis agentes prepara un sprint y los controles que importan no dependen del modelo (permisos por rol impuestos por el tablero, identidad por clave, aprobación humana antes de comprometer el sprint, historial que detecta alteraciones, entrada maliciosa que no altera el sistema), mapeados a Responsible AI, NIST AI RMF y EU AI Act, con pruebas y brechas a la vista. El nombre del proyecto no cambia.
- La vitrina de la Historia 4 se presenta como **recorrido de cinco minutos para revisores**, con un minuto por paso:
  1. qué produjo el equipo: el backlog de la cadena de ejemplo;
  2. dónde decidió una persona: la aprobación en el resumen y las propuestas de la retrospectiva;
  3. cómo se mapea a los marcos: la matriz de gobierno;
  4. qué riesgos quedan abiertos: el registro de riesgos;
  5. que funciona hoy: la insignia del CI.
- El resto de los entregables de la vitrina (ficha del sistema, informe de validación, acta representativa) quedan debajo del recorrido.

## Criterios de éxito
- SC-001: el backlog de una cadena con el modelo falso coincide con lo que tiene el tablero al cerrar (mismos títulos, descripciones, criterios, story points, estados, sprint y registros).
- SC-002: `equipo backlog` genera el backlog de las cinco cadenas publicadas, sin usar la base ni el modelo.
- SC-003: el `backlog.md` de cierre entra en las huellas y `equipo verificar` da "íntegra".
- SC-004: desde la vitrina del README, un clic lleva a cada entregable elegido, GitHub los muestra legibles y una prueba verifica que todos los enlaces existen.
- SC-005: el README abre con el párrafo de gobierno por diseño y el recorrido de cinco minutos, y cada paso del recorrido enlaza a un archivo que existe.
- SC-006: sin dependencias nuevas; `uv run pytest`, `uv run ruff check .`, la demo y el CI en verde.

## Última tarea, después de comprobar que todo funciona
Una vez cerrada esta spec, con el CI en verde y la vitrina comprobada:

- Decidir con el usuario si se agrega el README en inglés. Si se agrega: `README.en.md` con la misma estructura que `README.md`, un enlace "Español · English" arriba de los dos, una aclaración de que el resto de la documentación está en español, y una prueba en el CI que verifique que los dos tienen las mismas secciones y los mismos enlaces.
- Si se agrega el inglés, sumar una selección de documentos, no todos, con la misma convención (`<nombre>.en.md` o `.en.html` junto al original y enlace de idioma arriba de cada uno):
  - `docs/guia-paso-a-paso.html`: el recorrido paso a paso del sistema;
  - `docs/ficha-del-sistema.md`, `docs/gobierno-ia.md` y `docs/registro-de-riesgos.md`: lo que mira quien evalúa gobierno de IA;
  - `docs/datos-y-retiro.md`;
  - `SECURITY.md`, en un solo archivo bilingüe (español arriba, inglés abajo), porque GitHub muestra un único `SECURITY.md` en la pestaña Security.
  No se traducen `roles/`, `ceremonias/` ni `experimento/`: los leen los agentes, que trabajan en español, y cambiarlos cambiaría el comportamiento medido.
  Quedan en español el diseño, el informe de validación, las debilidades, las specs y las actas. Lo que produce el equipo (actas, backlog, resumen) está en español porque los agentes trabajan en español; los documentos en inglés lo dicen.
- La prueba de sincronía se extiende a cada par traducido: mismas secciones y mismos enlaces. En la matriz de gobierno en inglés, la prueba de evidencia también corre, así ninguna fila cita algo que no existe.
- Es la última tarea a propósito: el README cambia mientras se construyen las specs, y traducirlo antes obligaría a traducirlo dos veces.

## Fuera de alcance
- Editar el backlog o devolverlo al tablero.
- Una página web aparte o exportar a otras herramientas (Jira, CSV).
- Cambiar lo que hacen los agentes o las agendas.

## Preguntas para el plan
- Cómo se ordena el repaso de las actas cuando una cadena se cortó y se continuó.
- Qué hace `equipo backlog` con una cadena que ya tiene huellas, para no romper la verificación.
- Cómo se reconocen Dado, Cuando y Entonces en criterios escritos en una sola línea.
- Si las cadenas publicadas anteriores a la spec 009 necesitan algún ajuste.
