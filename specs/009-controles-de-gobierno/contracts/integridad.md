# Contrato: integridad del historial y de las actas

## Hash de una entrada del historial

```text
hash = SHA-256( (hash_anterior or "") + "\n" + contenido )
contenido = JSON (claves ordenadas, sin espacios, UTF-8 sin escapar) de las columnas guardadas
            de la entrada, sin id, hash ni hash_anterior
```

- `cambios` y `pedido` entran como el texto JSON guardado; `intervencion_humana`, como entero.
- El hash va en hexadecimal minúscula (64 caracteres).

## Huella de un archivo de acta

SHA-256 en hexadecimal del contenido del archivo, en bytes. La clave es la ruta relativa a `actas/<id_cadena>/`, con `/` como separador.

`cadena.json` no tiene huella (no puede contener la propia). `resumen.md` sí: su huella es la del texto que se escribe, calculada al cerrar la cadena, y la verificación la compara con la del archivo; **no regenera** el resumen, así que no depende de la versión del código.

`metricas.json`, `metricas.md`, `comparacion.json` y `comparacion.md`, en la raíz de la carpeta de la cadena, no tienen huella y la verificación no los compara: son derivados de las actas y se regeneran con `equipo medir`, también después del cierre. Si están, la verificación lo dice en una línea aparte, sin cambiar el resultado. La exclusión vale aunque `cadena.json` guarde una huella de ellos (cadena medida antes de cerrarse).

## Ancla del historial (recorte del final)

Al cerrar la cadena, `cadena.json` guarda `historial = {entradas, ultima_entrada, ultimo_hash, origen}`, leído del tablero con `ver_integridad`. `origen` es el `hash` de la primera entrada con hash.

Verificación, con el mismo `origen`: tiene que existir la entrada `ultima_entrada` con `ultimo_hash`, la cadena de hashes tiene que cuadrar hasta ella y tiene que haber al menos `entradas` entradas hasta ella. Con otro `origen` (el tablero se reinició) el ancla no es comparable y se avisa.

## Qué cubre y qué no

| Cubre | No cubre |
|---|---|
| Modificar, borrar o intercalar una entrada del historial | Lo que se escribió en el historial después del último cierre de cadena (no tiene ancla) |
| Recortar el final del historial hasta el último cierre de cadena (ancla) | Reescribir a la vez `cadena.json`, sus huellas y su ancla |
| Modificar, borrar o agregar un archivo de acta o el `resumen.md` después del cierre | Alteraciones antes del cierre de la cadena |
| (El resumen se verifica como un archivo más) | `cadena.json` no tiene huella propia: la verificación muestra su SHA-256 para que el usuario lo anote |
| | Cadenas y entradas anteriores a esta spec (sin hashes ni ancla) |
| | `metricas.json`, `metricas.md`, `comparacion.json` y `comparacion.md` (derivados; se regeneran con `equipo medir`) |

El encadenado con hash detecta alteraciones; no las impide. Las firmas y el almacenamiento externo quedan fuera de alcance.
