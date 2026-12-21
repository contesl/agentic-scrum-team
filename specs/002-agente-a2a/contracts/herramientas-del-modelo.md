# Contrato: lo que ve el modelo

Igual para los tres proveedores.

## Instrucciones de sistema

Fijas mientras el agente está levantado, en este orden:

1. Identidad: nombre, rol e id del agente, e integrantes del equipo (nombre, rol, id).
2. `roles/<rol>/instrucciones.md`.
3. Personalidad, si tiene.
4. Documentos de `conocimiento/`, cada uno con su nombre de archivo como título.

No incluyen la ceremonia, la profundidad, la hora ni ningún secreto.

Cada mensaje recibido empieza con una línea `[Mensaje de <nombre> (<id>)]`, o
`[Mensaje del usuario]`.

## Herramientas del tablero

Las de `herramientas` en `agente.yaml`, en ese orden, con el nombre, la descripción y el esquema que
publica el tablero, sin cambios. Se ejecutan con:

- `X-Agente`: el id del agente, de la configuración;
- `X-Ceremonia`: la del mensaje en curso, si tiene.

Un argumento extra como `agente` o `rol` no cambia los encabezados.

## Herramientas de consulta

Una por agente consultable, salvo uno mismo.

| Dato | Valor |
|---|---|
| Nombre | `consultar_<id>` (`consultar_po`, `consultar_dev-ana`) |
| Descripción | `Le hace una pregunta a <nombre> (<rol>) y devuelve su respuesta. Conviene usarla para: <cuando_consultarlo>` |
| Parámetros | `pregunta`: texto, obligatorio |

## Resultados

| Situación | Texto que recibe el modelo | `error` |
|---|---|---|
| El tablero aceptó | El contenido que devolvió | no |
| El tablero rechazó | Su mensaje, sin cambios | sí |
| El tablero no responde | `El tablero no responde. No se pudo usar <herramienta>.` | sí |
| Respuesta de una consulta | El texto del otro agente | no |
| `pregunta` vacía o faltante | `Falta la pregunta para <nombre>.` | sí |
| Límite de profundidad | `No podés consultar a <nombre>: esta conversación ya tiene <n> consultas encadenadas, que es el máximo. Respondé con lo que sabés.` | sí |
| El otro agente no está levantado | `<nombre> no está disponible. Seguí sin su respuesta.` | sí |
| El otro agente no responde a tiempo | `<nombre> no respondió en <s> segundos. Seguí sin su respuesta.` | sí |
| El otro agente devolvió un error | `<nombre> no pudo responder: <mensaje>` | sí |
| Herramienta no ofrecida | `La herramienta <nombre> no está disponible para vos.` | sí |
| Argumentos que no son un objeto | `Los argumentos de <herramienta> no son válidos.` | sí |
| El resultado no entra en el contexto | `El resultado de <herramienta> no entra en el contexto del modelo. Respondé con lo que tenés.` | sí |
| Fuera del límite de llamadas | `No se ejecutó: se alcanzó el máximo de <n> llamadas a herramientas por mensaje.` | sí |
