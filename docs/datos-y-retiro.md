# Datos y retiro del sistema

Versión 1.0, 24/12/2026. Qué datos usa esta implementación, a dónde van, cuánto se guardan y
cómo se retira el sistema.

## Qué datos entran

- La Feature y los requerimientos técnicos que carga la persona (`experimento/`).
- Las instrucciones y el conocimiento de cada rol (`roles/`).
- Lo que los agentes escriben en el tablero durante las ceremonias.

Son datos de prueba inventados. No se usan datos personales reales ni datos de clientes o
empleadores (principio VIII de la constitución).

## A dónde van

Cada turno de un agente envía al proveedor del modelo elegido en `.env` sus instrucciones, el
contexto de la ceremonia y lo que leyó del tablero. Con `falso` y `ollama` nada sale de la
computadora. Con `compatible` o `claude` los datos viajan al proveedor y quedan sujetos a sus
condiciones: un plan gratuito puede usar los prompts para mejorar su producto. Por eso, con datos
que no sean inventados, corresponde usar `ollama`.

## Qué se guarda y dónde

| Qué | Dónde | Cuánto tiempo |
|---|---|---|
| Tablero (stories, sprints, historial) | `datos/tablero.db`, copias en `datos/copias/` | Hasta que la persona lo borra |
| Actas de ceremonias y cadenas | `actas/` | Hasta que la persona las borra |
| Log de cada agente | `logs/` | Hasta que la persona los borra |
| Claves de API | `.env` | Hasta que la persona las borra |
| Clave de A2A de la levantada | `datos/clave-a2a` | Mientras el equipo está levantado: el lanzador la borra al detenerlo (si se cierra a la fuerza, se borra a mano o la reemplaza la próxima levantada) |

Ninguno se versiona en git, salvo las actas de la validación publicadas en `actas/`: las siete
cadenas de la vitrina del README, cada una con su `backlog.md` (el backlog que se reconstruye desde
las actas, sin usar el modelo), y `actas/LEEME.md`. El resto de `actas/` está en el `.gitignore`.
Los logs y las actas no contienen secretos. No hay borrado automático: la retención la decide la persona.

## Cómo se retira el sistema

1. Detener el equipo: `uv run python -m equipo detener`.
2. Borrar los datos locales: las carpetas `datos/`, `actas/` y `logs/`.
3. Borrar `.env` y revocar la clave en el panel del proveedor.
4. Borrar la carpeta del proyecto.

Con eso no queda nada del sistema en la computadora. Lo que ya se envió a un proveedor queda
sujeto a sus condiciones.
