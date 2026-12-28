"""Integridad del historial: hash de cada entrada encadenado con el de la anterior (spec 009).

Solo biblioteca estándar y sin importar nada de `tablero`: lo usan el almacén, `tablero.admin` y las
pruebas. El encadenado detecta alteraciones; no las impide.
"""

import hashlib
import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

# Columnas del contenido de una entrada, en el orden en que existen en la tabla `historial`.
COLUMNAS = (
    "momento",
    "agente",
    "rol",
    "ceremonia",
    "elemento",
    "accion",
    "cambios",
    "pedido",
    "resultado",
    "motivo_rechazo",
    "intervencion_humana",
    "regla",  # spec 013: código estable de la regla que frenó un rechazo; nulo en lo demás
)


def contenido(fila: Mapping[str, Any]) -> str:
    """El JSON, con claves ordenadas, de las columnas guardadas (sin id ni hashes).

    `cambios` y `pedido` entran como el texto JSON guardado e `intervencion_humana` como entero.
    `regla` entra solo si no es nula: así las entradas anteriores a la spec 013 y las aceptadas se
    verifican igual que antes, y quitar o cambiar la `regla` de una entrada nueva se detecta.
    """
    columnas = [c for c in COLUMNAS if c != "regla" or fila.get("regla") is not None]
    return json.dumps(
        {columna: fila.get(columna) for columna in columnas},
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )


def hash_de(fila: Mapping[str, Any], hash_anterior: str | None) -> str:
    """SHA-256 hexadecimal de `hash_anterior` (o vacío) + salto de línea + el contenido."""
    texto = f"{hash_anterior or ''}\n{contenido(fila)}"
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def corto(hash: str | None) -> str:
    return hash[:10] if hash else "—"


@dataclass(frozen=True)
class ResultadoHistorial:
    integro: bool
    entradas: int  # todas las filas
    verificadas: int  # las que tienen hash y cuadran
    sin_hash: int  # las anteriores a la spec 009
    ultima_entrada: int | None  # id de la última con hash
    ultimo_hash: str | None
    origen: str | None  # hash de la primera con hash: identifica la cadena de hashes
    alterada: int | None = None  # id de la primera entrada que no cuadra
    motivo: str | None = None


def _motivo(fila: Mapping[str, Any], ultimo_hash: str | None) -> str | None:
    """Por qué esta entrada con hash no cuadra, o None si cuadra."""
    id, propio, anterior = fila["id"], fila.get("hash"), fila.get("hash_anterior")
    if propio is None:
        return f"la entrada {id} perdió su hash"
    if propio != hash_de(fila, anterior):
        return f"la entrada {id} no coincide con su hash"
    if anterior != ultimo_hash:
        return f"la cadena se rompe en la entrada {id} (falta o cambió la anterior)"
    return None


def verificar_historial(filas: Iterable[Mapping[str, Any]]) -> ResultadoHistorial:
    """Comprueba las filas crudas del historial, en orden de id.

    Las entradas con hash NULL son un prefijo (las anteriores a esta spec). Desde la primera con
    hash, cada una tiene que traer `hash_anterior` igual al `hash` de la anterior y su `hash` tiene
    que coincidir con el recalculado.
    """
    filas = list(filas)
    sin_hash = verificadas = 0
    origen = ultimo_hash = ultima_entrada = None
    for fila in filas:
        if fila.get("hash") is None and ultimo_hash is None:
            sin_hash += 1
            continue
        motivo = _motivo(fila, ultimo_hash)
        if motivo is not None:
            return ResultadoHistorial(
                False, len(filas), verificadas, sin_hash, ultima_entrada, ultimo_hash, origen,
                fila["id"], motivo,
            )  # fmt: skip
        origen = origen or fila["hash"]
        ultimo_hash, ultima_entrada = fila["hash"], fila["id"]
        verificadas += 1
    return ResultadoHistorial(
        True, len(filas), verificadas, sin_hash, ultima_entrada, ultimo_hash, origen
    )


def comparar_ancla(
    filas: Iterable[Mapping[str, Any]], actual: ResultadoHistorial, ancla: Mapping[str, Any]
) -> tuple[str, str]:
    """Compara el ancla que guardó una cadena al cerrar con el historial de ahora.

    Devuelve `("ok", "")`, `("otra_epoca", texto)` si el tablero se reinició después (el origen es
    otro) o `("recortado", texto)` si la última entrada anotada ya no está, cambió o hay menos
    entradas hasta ella. Se supone que `actual` salió de `verificar_historial(filas)` y no tiene
    alteraciones.
    """
    if ancla.get("origen") != actual.origen:
        return "otra_epoca", "no es comparable: el tablero se reinició después de cerrarla"
    ultima = ancla.get("ultima_entrada")
    hasta = [f for f in filas if f["id"] <= (ultima or 0)]
    entrada = next((f for f in hasta if f["id"] == ultima), None)
    if entrada is None or entrada.get("hash") != ancla.get("ultimo_hash"):
        return (
            "recortado",
            f"anotó la entrada {ultima} ({corto(ancla.get('ultimo_hash'))}) y no está",
        )
    if len(hasta) < (ancla.get("entradas") or 0):
        return (
            "recortado",
            f"anotó {ancla['entradas']} entradas hasta la {ultima} y hay {len(hasta)}",
        )
    return "ok", ""
