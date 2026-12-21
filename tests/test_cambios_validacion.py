"""El registro de cambios de la validacion es coherente con las debilidades (FR-019, FR-020)."""

import re

from test_sala_limpia import RAIZ_REPO, terminos_en

# Roles que corrigen cada debilidad clasificada en `instrucciones` (tareas T040 a T043).
ROLES_DE = {
    "D1": ("po",),
    "D2": ("po",),
    "D3": ("qe",),
    "D6": ("ta",),
    "D11": ("po",),
    "D15": ("po",),
    "D17": ("po", "ta"),
    "D19": ("qe", "ta"),
}
METRICAS = {f"M{n}" for n in range(1, 9)} | {"M3b", "M4b", "revisión"}
_TEXTO_DE_ROL = re.compile(r"^roles/([^/]+)/(?:instrucciones\.md|conocimiento/.*)$")


def filas(documento, primera):
    """Las filas de la tabla cuyo primer encabezado es `primera`, como diccionarios."""
    lineas = (RAIZ_REPO / documento).read_text(encoding="utf-8-sig").splitlines()
    tabla = [[c.strip() for c in x.strip().strip("|").split("|")] for x in lineas if x[:1] == "|"]
    assert tabla and tabla[0][0] == primera, documento
    return [dict(zip(tabla[0], celdas, strict=True)) for celdas in tabla[2:]]


def debilidades():
    return {f["#"]: f for f in filas("docs/debilidades-agentes.md", "#")}


def cambios():
    return filas("docs/cambios-validacion.md", "Archivo")


def archivos(celda):
    """Las rutas de la celda `Archivo`: lo marcado como codigo fuera de los parentesis."""
    anterior = None
    while anterior != celda:
        anterior, celda = celda, re.sub(r"\([^()]*\)", "", celda)
    return re.findall(r"`([^`]+)`", celda)


def lista(celda):
    return [parte.strip() for parte in celda.split(",")]


def problemas(registro, tabla):
    """Lo que no cumple el registro de cambios frente a la tabla de debilidades."""
    salida = []
    for fila in registro:
        rutas = archivos(fila["Archivo"])
        if not rutas:
            salida.append(f"fila sin archivo: {fila['Archivo']}")
        salida += [f"no existe {r}" for r in rutas if not (RAIZ_REPO / r).exists()]
        nombradas = lista(fila["Debilidad"])
        salida += [f"no existe la debilidad {d}" for d in nombradas if d not in {*tabla, "ninguna"}]
        salida += [f"métrica desconocida {m}" for m in lista(fila["Métrica"]) if m not in METRICAS]

    con_fila = {d for fila in registro for d in lista(fila["Debilidad"])}
    corregidas = {
        d for d, f in tabla.items() if not f["Estado"].startswith(("abierta", "no es un defecto"))
    }
    salida += [f"{d} está corregida y no tiene fila" for d in sorted(corregidas - con_fila)]

    rutas = {ruta for fila in registro for ruta in archivos(fila["Archivo"])}
    roles_con_fila = {r.split("/")[1] for r in rutas if r.startswith("roles/")}
    textos = {ruta: m.group(1) for ruta in rutas if (m := _TEXTO_DE_ROL.match(ruta))}
    roles = set(textos.values()) | {r for d in corregidas for r in ROLES_DE.get(d, ())}
    salida += [f"el rol {r} no tiene fila" for r in sorted(roles - roles_con_fila)]
    for ruta in sorted(textos):
        origen = RAIZ_REPO / ruta
        for archivo in sorted(origen.rglob("*.md")) if origen.is_dir() else [origen]:
            if archivo.is_file():
                salida += [f"{ruta} menciona '{t}'" for t in terminos_en(archivo)]
    return salida


def test_el_registro_actual_es_coherente():
    assert problemas(cambios(), debilidades()) == []


def test_las_debilidades_van_de_d1_a_d21():
    assert list(debilidades()) == [f"D{n}" for n in range(1, 22)]


def test_cada_debilidad_de_instrucciones_tiene_su_rol():
    de_instrucciones = {
        d for d, f in debilidades().items() if f["Dónde se corrige"] == "instrucciones"
    }
    assert de_instrucciones == set(ROLES_DE)


def fila(archivo="`ceremonia/motor.py` (`x`)", debilidad="D1", metrica="M1"):
    return {"Archivo": archivo, "Debilidad": debilidad, "Métrica": metrica, "Commit": "pendiente"}


def test_la_guardia_informa_filas_invalidas():
    tabla = {"D1": {"Estado": "abierta"}}
    assert problemas([fila("`no/esta.py`", "D40", "M9")], tabla) == [
        "no existe no/esta.py",
        "no existe la debilidad D40",
        "métrica desconocida M9",
    ]


def test_la_guardia_pide_fila_para_lo_corregido_y_para_su_rol():
    tabla = {"D1": {"Estado": "corregida"}}
    assert problemas([], tabla) == ["D1 está corregida y no tiene fila", "el rol po no tiene fila"]
    assert problemas([fila("`roles/po/instrucciones.md`")], tabla) == []
