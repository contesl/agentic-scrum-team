"""Implementación SQLite del almacén del tablero (research R6)."""

import json
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from tablero.integridad import COLUMNAS, hash_de
from tablero.reglas import ESTADOS

Datos = dict[str, Any]

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS features (
    id TEXT PRIMARY KEY,
    titulo TEXT NOT NULL UNIQUE,
    descripcion TEXT NOT NULL,
    prioridad INTEGER NOT NULL,
    creada TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS stories (
    id TEXT PRIMARY KEY,
    feature TEXT NOT NULL,
    titulo TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    criterios_aceptacion TEXT NOT NULL,
    estado TEXT NOT NULL,
    tipo TEXT,
    informacion_sensible INTEGER NOT NULL DEFAULT 0,
    prioridad INTEGER NOT NULL,
    story_points INTEGER,
    riesgo INTEGER,
    sprint TEXT,
    asignada_a TEXT,
    bloqueada INTEGER NOT NULL DEFAULT 0,
    motivo_bloqueo TEXT,
    excepcion_dor INTEGER NOT NULL DEFAULT 0,
    motivo_excepcion_dor TEXT,
    creada TEXT NOT NULL,
    actualizada TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dor (
    story TEXT NOT NULL,
    criterio INTEGER NOT NULL,
    cumplido INTEGER NOT NULL,
    motivo TEXT NOT NULL,
    agente TEXT NOT NULL,
    rol TEXT NOT NULL,
    registrado TEXT NOT NULL,
    PRIMARY KEY (story, criterio)
);
CREATE TABLE IF NOT EXISTS registros (
    id TEXT PRIMARY KEY,
    story TEXT NOT NULL,
    tipo TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    responsable TEXT NOT NULL,
    estado TEXT NOT NULL,
    creado TEXT NOT NULL,
    cerrado TEXT
);
CREATE TABLE IF NOT EXISTS sprints (
    id TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    inicio TEXT NOT NULL,
    fin TEXT NOT NULL,
    capacity INTEGER NOT NULL,
    sprint_goal TEXT
);
CREATE TABLE IF NOT EXISTS historial (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    momento TEXT NOT NULL,
    agente TEXT NOT NULL,
    rol TEXT NOT NULL,
    ceremonia TEXT,
    elemento TEXT,
    accion TEXT NOT NULL,
    cambios TEXT NOT NULL,
    pedido TEXT NOT NULL,
    resultado TEXT NOT NULL,
    motivo_rechazo TEXT,
    intervencion_humana INTEGER NOT NULL DEFAULT 0,
    hash_anterior TEXT,
    hash TEXT,
    regla TEXT
);
CREATE TABLE IF NOT EXISTS contadores (
    prefijo TEXT PRIMARY KEY,
    valor INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS ceremonia_en_curso (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    ceremonia TEXT NOT NULL,
    desde TEXT NOT NULL
);
"""

_TABLAS = (
    "features",
    "stories",
    "dor",
    "registros",
    "sprints",
    "historial",
    "contadores",
    "ceremonia_en_curso",
)
_BOOLEANOS = {
    "informacion_sensible",
    "bloqueada",
    "excepcion_dor",
    "cumplido",
    "intervencion_humana",
}
_JSON = {"cambios", "pedido"}
# Orden por el número del id: US-2 antes que US-10.
_NUMERO_ID = "CAST(substr(id, instr(id, '-') + 1) AS INTEGER)"


def _a_dict(fila: sqlite3.Row) -> Datos:
    datos = dict(fila)
    for campo in _BOOLEANOS & datos.keys():
        datos[campo] = bool(datos[campo])
    for campo in _JSON & datos.keys():
        datos[campo] = json.loads(datos[campo])
    return datos


def _a_fila(datos: Datos) -> Datos:
    fila = dict(datos)
    for campo in _JSON & fila.keys():
        fila[campo] = json.dumps(fila[campo], ensure_ascii=False)
    for campo in _BOOLEANOS & fila.keys():
        fila[campo] = int(bool(fila[campo]))
    return fila


class AlmacenSqlite:
    def __init__(self, ruta: str | Path):
        self.ruta = str(ruta)
        self._local = threading.local()
        self._conexion_fija: sqlite3.Connection | None = None
        if self.ruta == ":memory:":
            # En memoria los datos viven en la conexión: se usa una sola todo el tiempo.
            self._conexion_fija = self._abrir()
        else:
            Path(self.ruta).parent.mkdir(parents=True, exist_ok=True)
        with self._conexion() as con:
            con.executescript(_ESQUEMA)
            self._migrar(con)

    @staticmethod
    def _migrar(con: sqlite3.Connection) -> None:
        """Una base anterior a la spec 009 no tiene las columnas de hash del historial, y una
        anterior a la spec 013 no tiene la `regla` de los rechazos."""
        existentes = {fila["name"] for fila in con.execute("PRAGMA table_info(historial)")}
        for columna in ("hash_anterior", "hash", "regla"):
            if columna not in existentes:
                con.execute(f"ALTER TABLE historial ADD COLUMN {columna} TEXT")

    # --- conexiones y transacciones ---

    def _abrir(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.ruta, isolation_level=None, timeout=5, check_same_thread=False)
        con.row_factory = sqlite3.Row
        return con

    @contextmanager
    def _conexion(self) -> Iterator[sqlite3.Connection]:
        """La conexión de la transacción en curso o, fuera de ella, una propia."""
        actual = getattr(self._local, "conexion", None)
        if actual is not None:
            yield actual
        elif self._conexion_fija is not None:
            yield self._conexion_fija
        else:
            con = self._abrir()
            try:
                yield con
            finally:
                con.close()

    @contextmanager
    def transaccion(self) -> Iterator[None]:
        if getattr(self._local, "conexion", None) is not None:
            yield
            return
        con = self._conexion_fija or self._abrir()
        con.execute("BEGIN IMMEDIATE")
        self._local.conexion = con
        try:
            yield
        except BaseException:
            con.execute("ROLLBACK")
            raise
        else:
            con.execute("COMMIT")
        finally:
            self._local.conexion = None
            if con is not self._conexion_fija:
                con.close()

    def _uno(self, sql: str, parametros: tuple = ()) -> Datos | None:
        with self._conexion() as con:
            fila = con.execute(sql, parametros).fetchone()
        return _a_dict(fila) if fila else None

    def _todos(self, sql: str, parametros: tuple = ()) -> list[Datos]:
        with self._conexion() as con:
            filas = con.execute(sql, parametros).fetchall()
        return [_a_dict(fila) for fila in filas]

    def _insertar(self, tabla: str, datos: Datos, reemplazar: bool = False) -> None:
        fila = _a_fila(datos)
        columnas = ", ".join(fila)
        marcas = ", ".join("?" for _ in fila)
        verbo = "INSERT OR REPLACE" if reemplazar else "INSERT"
        with self._conexion() as con:
            con.execute(
                f"{verbo} INTO {tabla} ({columnas}) VALUES ({marcas})", tuple(fila.values())
            )

    def _actualizar(self, tabla: str, id: str, cambios: Datos) -> None:
        if not cambios:
            return
        fila = _a_fila(cambios)
        asignaciones = ", ".join(f"{columna} = ?" for columna in fila)
        with self._conexion() as con:
            con.execute(f"UPDATE {tabla} SET {asignaciones} WHERE id = ?", (*fila.values(), id))

    # --- contadores ---

    def siguiente_id(self, prefijo: str) -> str:
        with self._conexion() as con:
            (valor,) = con.execute(
                "INSERT INTO contadores (prefijo, valor) VALUES (?, 1) "
                "ON CONFLICT (prefijo) DO UPDATE SET valor = valor + 1 RETURNING valor",
                (prefijo,),
            ).fetchone()
        return f"{prefijo}-{valor}"

    # --- Features ---

    def agregar_feature(self, feature: Datos) -> None:
        self._insertar("features", feature)

    def obtener_feature(self, id: str) -> Datos | None:
        return self._uno("SELECT * FROM features WHERE id = ?", (id,))

    def listar_features(self) -> list[Datos]:
        return self._todos(f"SELECT * FROM features ORDER BY {_NUMERO_ID}")

    def existe_feature_con_titulo(self, titulo: str) -> bool:
        return self._uno("SELECT id FROM features WHERE titulo = ?", (titulo,)) is not None

    # --- Stories ---

    def agregar_story(self, story: Datos) -> None:
        self._insertar("stories", story)

    def obtener_story(self, id: str) -> Datos | None:
        return self._uno("SELECT * FROM stories WHERE id = ?", (id,))

    def listar_stories(
        self, estado: str | None = None, feature: str | None = None, sprint: str | None = None
    ) -> list[Datos]:
        filtros = {"estado": estado, "feature": feature, "sprint": sprint}
        condiciones = [f"{campo} = ?" for campo, valor in filtros.items() if valor is not None]
        valores = tuple(valor for valor in filtros.values() if valor is not None)
        donde = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""
        return self._todos(
            f"SELECT * FROM stories {donde} ORDER BY prioridad, {_NUMERO_ID}", valores
        )

    def actualizar_story(self, id: str, cambios: Datos) -> None:
        self._actualizar("stories", id, cambios)

    def contar_por_estado(self) -> dict[str, int]:
        conteo = dict.fromkeys(ESTADOS, 0)
        with self._conexion() as con:
            for estado, cantidad in con.execute(
                "SELECT estado, COUNT(*) FROM stories GROUP BY estado"
            ):
                conteo[estado] = cantidad
        return conteo

    # --- DoR ---

    def guardar_dor(self, resultado: Datos) -> None:
        self._insertar("dor", resultado, reemplazar=True)

    def obtener_dor(self, story: str) -> list[Datos]:
        return self._todos("SELECT * FROM dor WHERE story = ? ORDER BY criterio", (story,))

    def borrar_dor(self, story: str) -> None:
        with self._conexion() as con:
            con.execute("DELETE FROM dor WHERE story = ?", (story,))

    # --- Registros ---

    def agregar_registro(self, registro: Datos) -> None:
        self._insertar("registros", registro)

    def obtener_registro(self, id: str) -> Datos | None:
        return self._uno("SELECT * FROM registros WHERE id = ?", (id,))

    def listar_registros(self, story: str) -> list[Datos]:
        return self._todos(
            f"SELECT * FROM registros WHERE story = ? ORDER BY {_NUMERO_ID}", (story,)
        )

    def actualizar_registro(self, id: str, cambios: Datos) -> None:
        self._actualizar("registros", id, cambios)

    # --- Sprints ---

    def agregar_sprint(self, sprint: Datos) -> None:
        self._insertar("sprints", sprint)

    def obtener_sprint(self, id: str) -> Datos | None:
        return self._uno("SELECT * FROM sprints WHERE id = ?", (id,))

    def listar_sprints(self) -> list[Datos]:
        return self._todos(f"SELECT * FROM sprints ORDER BY {_NUMERO_ID}")

    def actualizar_sprint(self, id: str, cambios: Datos) -> None:
        self._actualizar("sprints", id, cambios)

    # --- Historial ---

    def agregar_historial(self, entrada: Datos) -> None:
        """Guarda la entrada con su hash, encadenado con el de la última que tenga (spec 009)."""
        fila = _a_fila(entrada)
        completa = {columna: fila.get(columna) for columna in COLUMNAS}
        if completa["intervencion_humana"] is None:
            completa["intervencion_humana"] = 0
        with self.transaccion(), self._conexion() as con:
            ultima = con.execute(
                "SELECT hash FROM historial WHERE hash IS NOT NULL ORDER BY id DESC LIMIT 1"
            ).fetchone()
            anterior = ultima["hash"] if ultima else None
            completa["hash_anterior"] = anterior
            completa["hash"] = hash_de(completa, anterior)
            columnas = ", ".join(completa)
            marcas = ", ".join("?" for _ in completa)
            con.execute(
                f"INSERT INTO historial ({columnas}) VALUES ({marcas})", tuple(completa.values())
            )

    def listar_historial_con_hash(self) -> list[Datos]:
        """Las filas crudas, con los hashes, para verificar la integridad."""
        with self._conexion() as con:
            return [dict(f) for f in con.execute("SELECT * FROM historial ORDER BY id")]

    def resumen_integridad(self) -> Datos:
        """Cantidad de entradas, última con hash y origen de la cadena de hashes (spec 009)."""
        with self._conexion() as con:
            entradas = con.execute("SELECT COUNT(*) FROM historial").fetchone()[0]
            ultima = con.execute(
                "SELECT id, hash FROM historial WHERE hash IS NOT NULL ORDER BY id DESC LIMIT 1"
            ).fetchone()
            primera = con.execute(
                "SELECT hash FROM historial WHERE hash IS NOT NULL ORDER BY id LIMIT 1"
            ).fetchone()
        return {
            "entradas": entradas,
            "ultima_entrada": ultima["id"] if ultima else None,
            "ultimo_hash": ultima["hash"] if ultima else None,
            "origen": primera["hash"] if primera else None,
        }

    def listar_historial(
        self, story: str | None = None, ceremonia: str | None = None
    ) -> list[Datos]:
        filtros = {"elemento": story, "ceremonia": ceremonia}
        condiciones = [f"{campo} = ?" for campo, valor in filtros.items() if valor is not None]
        valores = tuple(valor for valor in filtros.values() if valor is not None)
        donde = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""
        columnas = "id, " + ", ".join(COLUMNAS)  # sin los hashes: las salidas no cambian
        return self._todos(f"SELECT {columnas} FROM historial {donde} ORDER BY id", valores)

    # --- Administración ---

    # --- Ceremonia en curso (spec 013) ---

    def ceremonia_en_curso(self) -> str | None:
        """La ceremonia que el programa facilitador registró como en curso, o None."""
        with self._conexion() as con:
            fila = con.execute("SELECT ceremonia FROM ceremonia_en_curso WHERE id = 1").fetchone()
        return fila["ceremonia"] if fila else None

    def guardar_ceremonia_en_curso(self, ceremonia: str | None, desde: str) -> None:
        """Registra la ceremonia en curso; con `None`, la cierra."""
        with self.transaccion(), self._conexion() as con:
            con.execute("DELETE FROM ceremonia_en_curso")
            if ceremonia is not None:
                con.execute(
                    "INSERT INTO ceremonia_en_curso (id, ceremonia, desde) VALUES (1, ?, ?)",
                    (ceremonia, desde),
                )

    def vaciar(self) -> None:
        with self.transaccion(), self._conexion() as con:
            for tabla in _TABLAS:
                con.execute(f"DELETE FROM {tabla}")
            con.execute("DELETE FROM sqlite_sequence")

    def copiar(self, destino: Path) -> None:
        destino = Path(destino)
        destino.parent.mkdir(parents=True, exist_ok=True)
        copia = sqlite3.connect(destino)
        try:
            with self._conexion() as con:
                con.backup(copia)
        finally:
            copia.close()
