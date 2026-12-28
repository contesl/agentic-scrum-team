"""Historial encadenado con hash (spec 009, Historia 1): hash, migración y verificación."""

import hashlib
import json
import sqlite3
import threading
import time

import pytest

from tablero.almacen_sqlite import AlmacenSqlite
from tablero.integridad import COLUMNAS, comparar_ancla, hash_de, verificar_historial

HISTORIAL_ANTERIOR = """
CREATE TABLE historial (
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
    intervencion_humana INTEGER NOT NULL DEFAULT 0
);
"""


def entrada(n=1, **cambios):
    datos = {
        "momento": f"2026-12-24T10:00:{n:02d}-03:00",
        "agente": "po",
        "rol": "PO",
        "ceremonia": None,
        "elemento": f"US-{n}",
        "accion": "crear_story",
        "cambios": [{"campo": "titulo", "antes": None, "despues": "Título ñandú"}],
        "pedido": {"titulo": "Título ñandú"},
        "resultado": "aceptado",
        "motivo_rechazo": None,
        "intervencion_humana": False,
    }
    return datos | cambios


@pytest.fixture
def almacen(tmp_path):
    return AlmacenSqlite(tmp_path / "tablero.db")


def cargar(almacen, cantidad):
    for n in range(1, cantidad + 1):
        almacen.agregar_historial(entrada(n))
    return almacen.listar_historial_con_hash()


# --- el hash ---


def test_el_hash_es_el_sha256_del_encadenado_con_el_contenido():
    fila = {
        "momento": "2026-12-24T10:00:00-03:00",
        "agente": "po",
        "rol": "PO",
        "ceremonia": None,
        "elemento": "US-1",
        "accion": "crear_story",
        "cambios": '[{"campo": "ñ"}]',
        "pedido": "{}",
        "resultado": "aceptado",
        "motivo_rechazo": None,
        "intervencion_humana": 1,
    }
    contenido = json.dumps(
        {c: fila[c] for c in COLUMNAS if c != "regla"},  # sin `regla`: como antes de la spec 013
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    esperado = hashlib.sha256(f"anterior\n{contenido}".encode()).hexdigest()
    assert hash_de(fila, "anterior") == esperado
    assert hash_de(fila | {"regla": None}, "anterior") == esperado  # nula: no entra al contenido
    assert hash_de(fila | {"regla": "permiso_rol"}, "anterior") != esperado
    assert len(esperado) == 64 and esperado == esperado.lower()
    # Sin hash anterior se encadena con el texto vacío; id y hashes no entran en el contenido.
    sin_anterior = hashlib.sha256(f"\n{contenido}".encode()).hexdigest()
    extra = fila | {"id": 9, "hash": "x", "hash_anterior": "y"}
    assert hash_de(extra, None) == sin_anterior


# --- la migración ---


def test_una_base_anterior_se_migra_sin_perder_datos(tmp_path):
    ruta = tmp_path / "vieja.db"
    con = sqlite3.connect(ruta)
    con.executescript(HISTORIAL_ANTERIOR)
    for n in (1, 2):
        con.execute(
            "INSERT INTO historial (momento, agente, rol, accion, cambios, pedido, resultado) "
            "VALUES (?, 'po', 'PO', 'crear_story', '[]', '{}', 'aceptado')",
            (f"2026-12-0{n}T10:00:00-03:00",),
        )
    con.commit()
    con.close()

    almacen = AlmacenSqlite(ruta)
    AlmacenSqlite(ruta)  # abrirla de nuevo no falla ni migra otra vez

    filas = almacen.listar_historial_con_hash()
    assert [f["id"] for f in filas] == [1, 2]
    assert all(f["hash"] is None and f["hash_anterior"] is None for f in filas)
    assert [f["momento"] for f in almacen.listar_historial()] == [
        "2026-12-01T10:00:00-03:00",
        "2026-12-02T10:00:00-03:00",
    ]


def test_la_cadena_empieza_en_la_primera_entrada_nueva_de_una_base_anterior(tmp_path):
    ruta = tmp_path / "vieja.db"
    con = sqlite3.connect(ruta)
    con.executescript(HISTORIAL_ANTERIOR)
    con.execute(
        "INSERT INTO historial (momento, agente, rol, accion, cambios, pedido, resultado) "
        "VALUES ('2026-12-01T10:00:00-03:00', 'po', 'PO', 'crear_story', '[]', '{}', 'aceptado')"
    )
    con.commit()
    con.close()
    almacen = AlmacenSqlite(ruta)

    filas = cargar(almacen, 2)

    assert filas[0]["hash"] is None
    assert filas[1]["hash_anterior"] is None  # la primera nueva no encadena con la vieja
    assert filas[2]["hash_anterior"] == filas[1]["hash"]
    resultado = verificar_historial(filas)
    assert (resultado.integro, resultado.verificadas, resultado.sin_hash) == (True, 2, 1)


# --- el encadenado y su verificación ---


def test_las_entradas_nuevas_se_encadenan_y_se_verifican(almacen):
    filas = cargar(almacen, 3)
    assert filas[0]["hash_anterior"] is None
    assert [f["hash_anterior"] for f in filas[1:]] == [f["hash"] for f in filas[:2]]
    resultado = verificar_historial(filas)
    assert (resultado.integro, resultado.verificadas, resultado.sin_hash) == (True, 3, 0)
    assert (resultado.ultima_entrada, resultado.ultimo_hash) == (3, filas[2]["hash"])
    assert resultado.origen == filas[0]["hash"]


def test_un_historial_vacio_es_integro(almacen):
    resultado = verificar_historial(almacen.listar_historial_con_hash())
    assert (resultado.integro, resultado.verificadas, resultado.ultimo_hash) == (True, 0, None)


def test_una_entrada_modificada_se_senala(almacen):
    filas = cargar(almacen, 4)
    filas[1] = filas[1] | {"accion": "borrar_story"}
    resultado = verificar_historial(filas)
    assert (resultado.integro, resultado.alterada) == (False, 2)
    assert "no coincide con su hash" in resultado.motivo


def test_una_entrada_borrada_del_medio_rompe_la_cadena_en_la_siguiente(almacen):
    filas = cargar(almacen, 4)
    del filas[1]
    resultado = verificar_historial(filas)
    assert (resultado.integro, resultado.alterada) == (False, 3)
    assert "la cadena se rompe" in resultado.motivo


def test_una_entrada_intercalada_se_senala(almacen):
    filas = cargar(almacen, 3)
    ajena = dict(filas[0]) | {"id": 99, "accion": "intrusa"}
    resultado = verificar_historial([filas[0], ajena, *filas[1:]])
    assert (resultado.integro, resultado.alterada) == (False, 99)


def test_una_entrada_que_pierde_su_hash_despues_de_una_con_hash(almacen):
    filas = cargar(almacen, 3)
    filas[2] = filas[2] | {"hash": None, "hash_anterior": None}
    resultado = verificar_historial(filas)
    assert (resultado.alterada, resultado.motivo) == (3, "la entrada 3 perdió su hash")


def test_cambiar_un_hash_a_mano_no_alcanza(almacen):
    """Quien cambia una entrada y recalcula solo su hash rompe la entrada que sigue."""
    filas = cargar(almacen, 3)
    nueva = filas[1] | {"accion": "borrar_story"}
    nueva["hash"] = hash_de(nueva, nueva["hash_anterior"])
    resultado = verificar_historial([filas[0], nueva, filas[2]])
    assert (resultado.integro, resultado.alterada) == (False, 3)


def test_el_ancla_detecta_el_recorte_del_final(almacen):
    filas = cargar(almacen, 4)
    actual = verificar_historial(filas)
    ancla = almacen.resumen_integridad()
    assert comparar_ancla(filas, actual, ancla) == ("ok", "")

    recortadas = filas[:3]
    recortada = verificar_historial(recortadas)
    estado, texto = comparar_ancla(recortadas, recortada, ancla)
    assert estado == "recortado" and "anotó la entrada 4" in texto

    estado, _ = comparar_ancla(filas, actual, ancla | {"origen": "otro"})
    assert estado == "otra_epoca"


def test_lo_escrito_despues_del_ancla_no_es_un_recorte(almacen):
    cargar(almacen, 2)
    ancla = almacen.resumen_integridad()
    filas = cargar(almacen, 0) + []
    almacen.agregar_historial(entrada(3))
    filas = almacen.listar_historial_con_hash()
    assert comparar_ancla(filas, verificar_historial(filas), ancla) == ("ok", "")


# --- las salidas no cambian ---


def test_listar_historial_no_devuelve_los_hashes(almacen):
    cargar(almacen, 2)
    for fila in almacen.listar_historial():
        assert "hash" not in fila and "hash_anterior" not in fila
        assert set(fila) == {"id", *COLUMNAS}
    assert [f["elemento"] for f in almacen.listar_historial(story="US-2")] == ["US-2"]


def test_vaciar_reinicia_la_cadena_de_hashes(almacen):
    cargar(almacen, 2)
    origen = almacen.resumen_integridad()["origen"]
    almacen.vaciar()
    assert almacen.resumen_integridad() == {
        "entradas": 0,
        "ultima_entrada": None,
        "ultimo_hash": None,
        "origen": None,
    }
    almacen.agregar_historial(entrada(1, momento="2026-12-25T10:00:00-03:00"))
    [fila] = almacen.listar_historial_con_hash()
    assert fila["hash_anterior"] is None and fila["hash"] != origen
    assert verificar_historial([fila]).integro


# --- concurrencia ---


def test_dos_escritores_concurrentes_no_bifurcan_la_cadena(tmp_path):
    ruta = tmp_path / "tablero.db"
    primero, segundo = AlmacenSqlite(ruta), AlmacenSqlite(ruta)  # como dos procesos
    errores = []

    def escribir(almacen, desde):
        try:
            for n in range(desde, desde + 25):
                almacen.agregar_historial(entrada(n % 60 + 1, elemento=f"US-{n}"))
                time.sleep(0.005)  # entrelaza a los dos: un lazo sin pausa deja sin turno a uno
        except Exception as error:  # pragma: no cover - solo si falla
            errores.append(error)

    hilos = [
        threading.Thread(target=escribir, args=(primero, 0)),
        threading.Thread(target=escribir, args=(segundo, 100)),
    ]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join(60)

    assert not errores
    filas = primero.listar_historial_con_hash()
    assert len(filas) == 50
    resultado = verificar_historial(filas)
    assert (resultado.integro, resultado.verificadas) == (True, 50)
    # Ninguna entrada es anterior a la misma: la cadena no se bifurcó (cada una lee el último
    # hash y escribe la suya dentro de la misma transacción).
    anteriores = [f["hash_anterior"] for f in filas]
    assert len(set(anteriores)) == len(anteriores)
    assert anteriores[1:] == [f["hash"] for f in filas[:-1]]
