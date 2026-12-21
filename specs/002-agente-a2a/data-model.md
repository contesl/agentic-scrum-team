# Data Model: Programa genérico de agente (spec 002)

Esta spec no agrega almacenamiento. Todo es configuración leída al arrancar o datos en memoria. El
único archivo que se escribe es el log.

## Configuración (inmutable después de arrancar)

### Agente (`config/equipo.yaml` + `config/sistema.yaml`)

| Campo | Origen | Regla |
|---|---|---|
| `id`, `nombre`, `rol` | `equipo.yaml` | Los valida `tablero.configuracion.cargar_equipo` |
| `personalidad` | `equipo.yaml` | Opcional; si está, texto no vacío |
| `host`, `puerto` | `sistema.yaml`, sección `agentes` | Puerto obligatorio, entre 1024 y 65535, sin repetir en todo el sistema |

### Rol (`roles/<rol en minúsculas>/`)

| Campo | Origen | Regla |
|---|---|---|
| `instrucciones` | `instrucciones.md` | Obligatorio, no vacío |
| `conocimiento` | `conocimiento/*.md`, `*.txt` | La carpeta puede estar vacía o faltar. Otro tipo de archivo es un error, salvo los que empiezan con punto |
| `descripcion` | `agente.yaml` | Obligatorio |
| `skills` | `agente.yaml` | Al menos una, con `id`, `nombre`, `descripcion` y `etiquetas` |
| `cuando_consultarlo` | `agente.yaml` | Obligatorio |
| `herramientas` | `agente.yaml` | Lista sin repetidos; todas existen en el tablero |
| `consultas` | `agente.yaml` | `todos` o lista de ids del equipo. El propio id se ignora |

### ConfigAgente

Lo que usa el programa: el agente, su rol, el equipo completo, los agentes consultables (id, nombre,
rol, URL, `cuando_consultarlo`), la URL del tablero y el entorno.

### Entorno (`.env`)

Proveedor, opciones del modelo, límites y tiempos. Variables y valores por defecto en
[contracts/configuracion.md](contracts/configuracion.md). La API key no aparece en su representación
de texto.

## Datos en memoria

### Pedido (inmutable, uno por mensaje recibido)

| Campo | Tipo | Regla |
|---|---|---|
| `texto` | texto | No vacío |
| `conversacion` | texto | `contextId` de A2A; si no viene, lo genera el SDK |
| `remitente` | texto | `usuario` o un id del equipo |
| `ceremonia` | texto o nada | Formato de `validar_ceremonia` |
| `profundidad` | entero ≥ 0 | 0 si no viene |

Se pasa a cada herramienta: de acá salen `X-Ceremonia` y los datos de las consultas. `X-Agente` sale
de `ConfigAgente`.

### Conversación

`contextId` → lista de mensajes neutros + candado. Vive mientras el proceso esté levantado.

### Mensaje neutro

| `rol` | Campos |
|---|---|
| `usuario` | `texto` |
| `asistente` | `texto`, `llamadas`, `crudo` |
| `herramientas` | `resultados`: uno por llamada, con `id`, `nombre`, `texto`, `error` |

- Un **intercambio** empieza en un mensaje `usuario` y termina en un `asistente` sin llamadas. Es la
  unidad que se guarda y se recorta.
- Toda llamada tiene exactamente un resultado, en el mismo orden.
- `crudo` es la respuesta original del proveedor; se descarta en los mensajes que quedan después de
  un recorte (research R8).

### Llamada, Respuesta y Herramienta

| Dato | Campos |
|---|---|
| Llamada | `id`, `nombre`, `argumentos` (diccionario) |
| Respuesta del modelo | `texto`, `llamadas`, `cortada` (por tokens), `crudo` |
| Herramienta | `nombre`, `descripcion`, `esquema` (JSON Schema), `ejecutar(argumentos, pedido)` |
| Resultado | `texto`, `error` (sí/no) |

### Evento de log

`momento`, `agente`, `ceremonia`, `conversacion`, `tipo`, `contenido`. Tipos: `recibido`,
`herramienta`, `resultado`, `consulta`, `respuesta`, `aviso`, `error`. Formato en
[contracts/comandos-y-log.md](contracts/comandos-y-log.md).

## Procesamiento de un mensaje

```text
recibido ─► validar metadata y texto ──(inválido)──► error A2A en español
   │
   ▼
esperar el candado de la conversación ─► recortar el historial si no entra
   │
   ▼
¿el pedido entra en el contexto? ◄──────────────────────────────────┐
   ├─ no, primera llamada ► error A2A; la memoria queda como estaba  │
   ├─ no, por los últimos resultados ► reemplazarlos ► CIERRE        │
   └─ sí ► llamar al modelo                                          │
        ├─ falla ─────────► error A2A; la memoria queda como estaba  │
        ├─ cortada ───────► texto + aviso ─► FIN                     │
        ├─ sin llamadas ──► texto (vacío: error) ─► FIN              │
        └─ con llamadas ──► ejecutar las que entran en el límite     │
              ├─ entraron todas ─────────────────────────────────────┘
              └─ alguna no entró ► CIERRE

CIERRE: última llamada, sin herramientas ► texto + aviso ► FIN

FIN: guardar el intercambio, registrar la respuesta, responder
```

- Las llamadas de una misma respuesta se ejecutan **en orden, de a una**: el resultado es repetible y
  los cambios en el tablero quedan en el orden que pidió el modelo.
- Cuentan para el límite todas las llamadas que pide el modelo, también las rechazadas y las
  inválidas.
- Si el modelo pide justo el máximo, se ejecutan todas y sigue con una vuelta más: si responde con
  texto no hay aviso; si pide otra herramienta, se cierra con aviso.
- Si la última llamada no trae texto, o una respuesta cortada por tokens no lo tiene, la respuesta es
  solo el aviso de corte.
- Después de un corte, la memoria guarda el texto final **con el aviso**, sin llamadas ni `crudo`. Nunca
  se guarda un mensaje del asistente sin texto y sin llamadas.
