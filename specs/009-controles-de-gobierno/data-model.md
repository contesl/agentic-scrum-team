# Modelo de datos: Controles de gobierno

## Entrada de historial (tabla `historial`, dos columnas nuevas)

| Campo | Tipo | Regla |
|---|---|---|
| `hash_anterior` | TEXT, nulable | `hash` de la entrada previa con hash; NULL en la primera de la cadena y en las entradas anteriores a esta spec |
| `hash` | TEXT, nulable | SHA-256 en hexadecimal de `hash_anterior` (o vacío) + `"\n"` + JSON con claves ordenadas de las columnas guardadas, sin `id`, `hash` ni `hash_anterior`; NULL en las entradas anteriores |

- **Invariante**: las entradas con `hash` NULL son un prefijo del historial; desde la primera con hash, todas tienen hash y `hash_anterior` igual al `hash` de la anterior.
- **Nuevas acciones del usuario**: `aprobar_cadena` y `rechazar_cadena` (actor `usuario`, `intervencion_humana`, elemento = id de la cadena, `pedido` = `{cadena, eslabon, espera, motivo}`).
- **Unicidad de la decisión**: a lo sumo una entrada `aprobar_cadena` o `rechazar_cadena` por `(elemento, pedido.eslabon, pedido.espera)`; la garantiza `decision-cadena` dentro de la transacción que escribe.
- **Lectura nueva `ver_integridad`** (solo lectura, todos los roles): devuelve `{entradas, ultima_entrada, ultimo_hash, origen}`; `origen` es el `hash` de la primera entrada con hash e identifica la cadena de hashes (cambia si se reinicia el tablero).

## `cadena.json` (campos nuevos, todos opcionales)

| Campo | Dónde | Contenido |
|---|---|---|
| `estado` | cadena | agrega `esperando_aprobacion` y `terminada_con_observaciones` a `en_curso`, `cortada`, `terminada`, `descartada` |
| `observaciones` | cadena | lista de textos; vacía si todo cuadra |
| `huellas` | cadena | `{ruta relativa: sha256}`; solo en estados finales; sin `cadena.json` (no puede llevar su propia huella); `resumen.md` va con la huella del texto escrito |
| `historial` | cadena | ancla al cerrar: `{entradas, ultima_entrada, ultimo_hash, origen}`; solo en estados finales; ausente en cadenas anteriores o si el tablero no respondió |
| `aprobacion_pendiente` | cadena | `{eslabon, espera, candidatas: [{story, titulo, estado}], compuerta}` mientras espera; se borra al decidir |
| `aprobacion` | eslabón | `{estado: pendiente\|aprobada\|rechazada, espera, momento, motivo}`; `espera` cuenta las veces que el eslabón pidió aprobación (1, 2, ...); ausente si el eslabón no la exige |
| `requiere_aprobacion` | eslabón de `config` | booleano; `ceremonias/cadena.yaml` lo trae en `true` en el Planning |

## Estados de la cadena

```text
en_curso ──► terminada
   │    └──► terminada_con_observaciones
   ├──► cortada ──continuar──► en_curso
   │       ▲  └──descartar──► descartada
   └──► esperando_aprobacion ──aprobar──► en_curso
              │ rechazar ──► cortada (motivo: aprobación rechazada)
              └ descartar ──► descartada
```

- `terminada` y `terminada_con_observaciones` son finales: `equipo cadena` sale con 0 y 1.
- `esperando_aprobacion` no es final ni falla: `equipo cadena` sale con 3.
- Una cadena `esperando_aprobacion` cuenta como "sin terminar": no se puede iniciar otra mientras tanto.

## Entidades

- **Observación**: texto que explica qué comprobación del resultado falló; en `cadena.json` y en el resumen.
- **Huella de acta**: SHA-256 de un archivo de la cadena, guardada al cerrarla.
- **Ancla del historial**: cantidad de entradas, id y hash de la última y origen de la cadena de hashes, guardados en `cadena.json` al cerrarla; permite detectar el recorte del final del historial.
- **Espera de aprobación**: cada vez que un eslabón con aprobación pide la decisión; tiene un número (`espera`) y a lo sumo una decisión.
- **Marca de contenido generado**: primera línea de `acta.md` y `resumen.md`, con proveedor y modelo.
