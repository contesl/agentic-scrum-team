# Contrato: la vitrina del README

## Dónde

1. Debajo del título y de su frase: el párrafo **Gobierno por diseño para agentes de IA** (el nombre del proyecto no cambia).
2. Entre el índice de enlaces y «En pocas palabras»: la sección **Vitrina**.

## Párrafo de gobierno por diseño

Un solo párrafo, en español. Dice, sin repetir lo de la vitrina: seis agentes preparan un sprint; los controles que importan no dependen del modelo (permisos por rol impuestos por el tablero, identidad por clave, aprobación humana antes de comprometer el sprint, historial que detecta alteraciones, entrada maliciosa que no altera el sistema); están mapeados a Responsible AI, NIST AI RMF y EU AI Act; hay pruebas y brechas a la vista. Enlaza a la matriz de gobierno.

## Sección «Vitrina»

**Recorrido de cinco minutos para revisores** (un minuto por paso):

| Paso | Qué ver | Enlace |
|---|---|---|
| 1 | Qué produjo el equipo: el backlog de la cadena de ejemplo | `actas/2026-12-27_11-28-53_cadena/backlog.md` |
| 2 | Dónde decidió una persona: la aprobación en el resumen y las propuestas de la retrospectiva con la decisión de descartar una | `actas/2026-12-27_11-28-53_cadena/resumen.md` y `.../decisiones.json` |
| 3 | Cómo se mapea a los marcos: la matriz de gobierno | `docs/gobierno-ia.md` |
| 4 | Qué riesgos quedan abiertos | `docs/registro-de-riesgos.md` |
| 5 | Que funciona hoy: la insignia del CI | enlace externo al flujo del CI |

**Y después** (cada uno con una línea de qué es): la ficha del sistema, el informe de validación y un acta del Backlog Refinement de la cadena de ejemplo.

**Pie:** qué abrir tras una corrida propia (`resumen.md`, `backlog.md`, `equipo propuestas ver <id>`) y el comando `uv run python -m equipo backlog <id>`.

**Lugar previsto:** una fila al final de la tabla «Y después», precedida de un comentario `<!-- lugar previsto: entregables de la spec 012 -->`. No nombra lo que traerá.

## Reglas de los enlaces (las comprueba `tests/test_vitrina.py`)

1. Todo enlace relativo del párrafo y de la vitrina apunta a un archivo que existe.
2. Ninguno apunta a algo que git ignora: tiene que existir en una copia limpia de cualquiera de los dos repositorios.
3. Los enlaces a `actas/` solo pueden ser a las siete cadenas publicadas.
4. Los cinco pasos del recorrido están y cada uno tiene al menos un enlace.
5. Los enlaces externos solo se revisan por su forma (el del CI debe ser de GitHub Actions).

## Las siete cadenas publicadas

`2026-12-06_11-51-51_cadena`, `2026-12-07_13-39-09_cadena`, `2026-12-08_11-21-34_cadena`, `2026-12-09_18-42-45_cadena`, `2026-12-10_17-56-35_cadena`, `2026-12-26_13-46-29_cadena` y `2026-12-27_11-28-53_cadena`. En el `.gitignore` se escriben con `/actas/*` y una excepción `!/actas/<id>/` por cada una. Se publica también `actas/LEEME.md`, que explica que las tres primeras normalizaron los nombres de estados y ceremonias. No se publican `2026-12-06_11-32-30_cadena` ni `2026-12-27_11-08-42_cadena`.
