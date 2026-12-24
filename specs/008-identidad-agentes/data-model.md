# Modelo de datos: Identidad por agente

No hay cambios en la base SQLite. Las entidades viven en memoria, por levantada.

## Clave de agente

- **Qué es**: secreto aleatorio de una levantada (`secrets.token_urlsafe(32)`).
- **Dueño**: un agente del equipo; la conocen solo ese agente y el tablero.
- **Ciclo de vida**: nace en `equipo levantar`, muere al detenerse el equipo. No se guarda en ningún archivo.
- **Reglas**: distinta para cada agente y distinta en cada levantada; solo existe para los agentes levantados.

## Mapa de claves (en el tablero)

- `id de agente → clave`, leído del entorno al arrancar (`TABLERO_CLAVES`).
- **Validación al arrancar**: no vacío; todos los ids pertenecen a `config/equipo.yaml`; ninguna clave vacía. Si falla, el tablero no arranca.

## Identidad verificada

- La `Identidad(agente, nombre, rol)` que ya existe (`tablero/configuracion.py`), obtenida de la clave y no del encabezado.
- **Regla**: si el agente declarado en `X-Agente` no es el de la clave, no hay identidad verificada.

## Rechazo de identidad

- Entrada de historial ya existente con `resultado = rechazado`.
- **Campos**: `agente = "no autenticado"`, `rol = ""`, `motivo_rechazo` con el nombre declarado, `pedido` con los parámetros; nunca la clave ni los encabezados.
- **Efecto sobre el tablero**: ninguno, salvo esta entrada.
