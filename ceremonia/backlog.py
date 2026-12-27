"""El backlog de una cadena, reconstruido solo desde sus actas (spec 011).

Lee `cadena.json` y el `acta.json` de **todas** las corridas de cada eslabón, junta los cambios
aceptados que dejaron en `cambios_tablero` y los aplica por el `id` del historial del tablero, que
es el orden en que se aplicaron. No usa la base del tablero ni el modelo: son archivos. Lo que no
figura en las actas no se inventa. Ver `specs/011-backlog-legible/data-model.md`.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ceremonia.acta import escribir_documento, leer_acta, marca_ia
from ceremonia.huellas import DECISIONES, LINEA_RETROSPECTIVA

CADENA_JSON = "cadena.json"
ACEPTADO = "aceptado"
CREAR_STORY = "crear_story"
LISTA = "Ready"

CAMPOS_DE_STORY = (
    "feature",
    "titulo",
    "descripcion",
    "criterios_aceptacion",
    "tipo",
    "informacion_sensible",
    "prioridad",
    "story_points",
    "riesgo",
    "estado",
    "sprint",
    "excepcion_dor",
    "motivo_excepcion_dor",
    "asignada_a",
    "bloqueada",
    "motivo_bloqueo",
)
CAMPOS_DE_SPRINT = ("nombre", "inicio", "fin", "capacity", "sprint_goal")
PREFIJO_DOR = "dor criterio "
PREFIJO_REGISTRO = "registro "


@dataclass
class StoryReconstruida:
    id: str
    feature: str | None = None
    titulo: str | None = None
    descripcion: str | None = None
    criterios_aceptacion: str | None = None
    tipo: str | None = None
    informacion_sensible: Any = None
    prioridad: Any = None
    story_points: Any = None
    riesgo: Any = None
    estado: str | None = None
    sprint: str | None = None
    excepcion_dor: Any = None
    motivo_excepcion_dor: str | None = None
    asignada_a: str | None = None
    bloqueada: Any = None
    motivo_bloqueo: str | None = None
    dor: dict[int, dict] = field(default_factory=dict)
    registros: dict[str, dict] = field(default_factory=dict)
    creada_en: str | None = None
    lista_en: str | None = None
    rechazos: int = 0


@dataclass
class SprintReconstruido:
    id: str
    nombre: str | None = None
    inicio: str | None = None
    fin: str | None = None
    capacity: Any = None
    sprint_goal: str | None = None


@dataclass
class BacklogDeCadena:
    cadena: str
    estado: str
    features: list[dict] = field(default_factory=list)
    tramos: list[tuple[str, str]] = field(default_factory=list)  # (proveedor, modelo)
    stories: dict[str, StoryReconstruida] = field(default_factory=dict)
    sprints: dict[str, SprintReconstruido] = field(default_factory=dict)
    faltan: list[tuple[int, str, str]] = field(default_factory=list)  # (eslabón, título, corrida)
    sin_creacion: list[str] = field(default_factory=list)
    desconocidos: dict[str, int] = field(default_factory=dict)  # campo no reconocido → cantidad
    aceptados: int = 0
    rechazados: int = 0
    rechazos_sin_story: int = 0
    retrospectiva: dict | None = None  # None: la cadena no tuvo retrospectiva terminada

    @property
    def no_mostrados(self) -> int:
        """Cambios aceptados cuyo campo no se reconoce: no se aplican."""
        return sum(self.desconocidos.values())

    def no_reconocido(self, campo: Any) -> None:
        self.desconocidos[str(campo)] = self.desconocidos.get(str(campo), 0) + 1

    def comprometido(self, sprint: str) -> int:
        """Los story points de las stories del sprint (las Dropped no cuentan)."""
        return sum(
            s.story_points or 0
            for s in self.stories.values()
            if s.sprint == sprint and s.estado != "Dropped" and isinstance(s.story_points, int)
        )

    def stories_del_sprint(self, sprint: str) -> list[StoryReconstruida]:
        return [s for s in self.stories.values() if s.sprint == sprint]


class ErrorBacklog(Exception):
    """Un problema de lectura que impide armar el backlog: el mensaje lo ve el usuario."""


def _clave_de_story(id: str) -> tuple[int, str]:
    numero = id.rsplit("-", 1)[-1]
    return (int(numero), id) if numero.isdigit() else (0, id)


def _leer_entradas(
    carpeta: Path, cadena: dict, backlog: BacklogDeCadena
) -> tuple[list[dict], dict[str, str]]:
    """Las entradas de todas las corridas y el título del eslabón de cada corrida."""
    entradas: list[dict] = []
    eslabon_de: dict[str, str] = {}
    for eslabon in cadena.get("eslabones") or []:
        titulo = eslabon.get("titulo") or eslabon.get("ceremonia") or ""
        for corrida in eslabon.get("corridas") or []:
            eslabon_de[corrida] = titulo
            acta = leer_acta(carpeta / corrida / "acta.json")
            if acta is None:
                backlog.faltan.append((eslabon.get("numero", 0), titulo, corrida))
                continue
            entradas += [e for e in acta.get("cambios_tablero") or [] if isinstance(e, dict)]
    return entradas, eslabon_de


def _ordenadas(entradas: list[dict]) -> list[dict]:
    """Por `id` del historial; una entrada con un `id` repetido vale una vez."""
    vistos: set = set()
    unicas = []
    for e in entradas:
        numero = e.get("id")
        if isinstance(numero, int):
            if numero in vistos:
                continue
            vistos.add(numero)
        unicas.append(e)

    def clave(par: tuple[int, dict]) -> tuple:
        posicion, entrada = par
        numero = entrada.get("id")
        return (numero if isinstance(numero, int) else float("inf"), posicion)

    return [e for _, e in sorted(enumerate(unicas), key=clave)]


def _story(backlog: BacklogDeCadena, id: str) -> StoryReconstruida:
    if id not in backlog.stories:
        backlog.stories[id] = StoryReconstruida(id)
    return backlog.stories[id]


def _aplicar_a_story(
    backlog: BacklogDeCadena, story: StoryReconstruida, entrada: dict, donde: str
) -> None:
    for cambio in entrada.get("cambios") or []:
        campo, despues = cambio.get("campo"), cambio.get("despues")
        if campo in CAMPOS_DE_STORY:
            setattr(story, campo, despues)
            if campo == "estado" and despues == LISTA:
                story.lista_en = donde
        elif isinstance(campo, str) and campo.startswith(PREFIJO_DOR):
            numero = campo.removeprefix(PREFIJO_DOR).strip()
            if numero.isdigit() and isinstance(despues, dict):
                story.dor[int(numero)] = despues
            else:
                backlog.no_reconocido(campo)
        elif isinstance(campo, str) and campo.startswith(PREFIJO_REGISTRO):
            if isinstance(despues, dict):
                story.registros[campo.removeprefix(PREFIJO_REGISTRO).strip()] = despues
            else:
                backlog.no_reconocido(campo)
        else:
            backlog.no_reconocido(campo)


def _aplicar_a_sprint(backlog: BacklogDeCadena, entrada: dict) -> None:
    id = entrada["elemento"]
    sprint = backlog.sprints.setdefault(id, SprintReconstruido(id))
    for cambio in entrada.get("cambios") or []:
        campo = cambio.get("campo")
        if campo in CAMPOS_DE_SPRINT:
            setattr(sprint, campo, cambio.get("despues"))
        else:
            backlog.no_reconocido(campo)


def _es_story(elemento: Any) -> bool:
    return isinstance(elemento, str) and elemento.startswith("US-")


def _es_sprint(elemento: Any) -> bool:
    return isinstance(elemento, str) and elemento.startswith("S-")


def _decisiones_de(carpeta: Path) -> tuple[list[dict], bool]:
    """Lo de `decisiones.json` y si el archivo está; si no se entiende, es como si no hubiera."""
    ruta = carpeta / DECISIONES
    if not ruta.is_file():
        return [], False
    datos = leer_acta(ruta)
    lista = datos.get("decisiones") if isinstance(datos, dict) else None
    return ([d for d in lista if isinstance(d, dict)] if isinstance(lista, list) else []), True


def _retrospectiva(carpeta: Path, cadena: dict) -> dict | None:
    """Cuántas propuestas dejó la retrospectiva y qué decidió la persona de cada una."""
    eslabon = next(
        (
            e
            for e in cadena.get("eslabones") or []
            if e.get("ceremonia") == "retrospectiva"
            and e.get("estado") == "terminado"
            and e.get("corridas")
        ),
        None,
    )
    if eslabon is None:
        return None
    corrida = eslabon["corridas"][-1]
    acta = leer_acta(carpeta / corrida / "acta.json")
    if acta is None:
        return {"ilegible": corrida}
    propuestas = [p.get("id") for p in acta.get("propuestas") or [] if isinstance(p, dict)]
    decisiones, hay_archivo = _decisiones_de(carpeta)
    decidida = {
        d.get("propuesta"): d.get("decision")
        for d in decisiones
        if d.get("corrida") == corrida and d.get("propuesta") in propuestas
    }
    return {
        "propuestas": len(propuestas),
        "aprobadas": sum(1 for v in decidida.values() if v == "aprobada"),
        "descartadas": sum(1 for v in decidida.values() if v == "descartada"),
        "archivo": hay_archivo,
    }


def reconstruir_backlog(carpeta: Path, estado: str | None = None) -> BacklogDeCadena:
    """El backlog de la cadena de `carpeta` (`actas/<id>/`). Levanta `ErrorBacklog` si no hay
    un `cadena.json` que leer. `estado`: el de la cadena, si todavía no está en `cadena.json`
    (al cerrarse, el archivo se escribe después de las huellas)."""
    cadena = leer_acta(carpeta / CADENA_JSON)
    if cadena is None:
        raise ErrorBacklog(f"No se pudo leer {CADENA_JSON} de {carpeta.name}.")
    backlog = BacklogDeCadena(
        cadena=cadena.get("id") or carpeta.name,
        estado=estado or cadena.get("estado") or "desconocido",
        features=list(cadena.get("features") or []),
        tramos=[(t.get("proveedor", ""), t.get("modelo", "")) for t in cadena.get("tramos") or []],
    )
    backlog.retrospectiva = _retrospectiva(carpeta, cadena)
    entradas, eslabon_de = _leer_entradas(carpeta, cadena, backlog)
    creadas: set[str] = set()
    rechazadas = []
    for entrada in _ordenadas(entradas):
        if entrada.get("resultado") != ACEPTADO:
            rechazadas.append(entrada)
            continue
        backlog.aceptados += 1
        elemento = entrada.get("elemento")
        donde = eslabon_de.get(entrada.get("ceremonia"), entrada.get("ceremonia") or "")
        if _es_story(elemento):
            story = _story(backlog, elemento)
            if entrada.get("accion") == CREAR_STORY:
                creadas.add(elemento)
                story.creada_en = donde
            _aplicar_a_story(backlog, story, entrada, donde)
        elif _es_sprint(elemento):
            _aplicar_a_sprint(backlog, entrada)
        else:
            for cambio in entrada.get("cambios") or []:
                campo = str(cambio.get("campo"))
                backlog.no_reconocido(campo)
    for entrada in rechazadas:
        backlog.rechazados += 1
        if entrada.get("elemento") in backlog.stories:
            backlog.stories[entrada["elemento"]].rechazos += 1
        else:
            backlog.rechazos_sin_story += 1
    backlog.stories = dict(sorted(backlog.stories.items(), key=lambda par: _clave_de_story(par[0])))
    backlog.sin_creacion = [id for id in backlog.stories if id not in creadas]
    return backlog


# --- el documento ---

BACKLOG_MD = "backlog.md"
SIN_DATO = "—"
_AL_INICIO = re.compile(r"^(?:([#>+\-*|])|(\d+)([.)]))")
_PALABRA = re.compile(r"^(Dado|Cuando|Entonces|Y|Pero)\b(.*)$", re.IGNORECASE | re.DOTALL)
_BUSCAR = {
    "cuando": re.compile(r"\bcuando\b", re.IGNORECASE),
    "entonces": re.compile(r"\bentonces\b", re.IGNORECASE),
}


def _escapar(texto: str) -> str:
    """Que una línea de texto libre no cambie la estructura del documento."""
    texto = texto.replace("<", "\\<")
    return _AL_INICIO.sub(
        lambda m: f"\\{m.group(1)}" if m.group(1) else f"{m.group(2)}\\{m.group(3)}", texto, 1
    )


def _celda(valor: Any) -> str:
    """El valor para una celda de tabla: una línea, con `|` escapado."""
    if valor is None or valor == "":
        return SIN_DATO
    return " ".join(str(valor).split()).replace("|", "\\|").replace("<", "\\<")


def _con_palabra(texto: str) -> str:
    """`- ` y la palabra de Gherkin del principio en negrita, si la tiene."""
    texto = texto.replace("<", "\\<")
    m = _PALABRA.match(texto)
    return f"- **{m.group(1)}**{m.group(2)}" if m else f"- {_escapar(texto)}"


def _partir_escenario(linea: str) -> list[str]:
    """`Dado … cuando … entonces …` en una sola línea, partido en tres; si no, la misma línea."""
    if not linea[:4].lower() == "dado":
        return [linea]
    cuando = _BUSCAR["cuando"].search(linea, 4)
    entonces = _BUSCAR["entonces"].search(linea, cuando.end()) if cuando else None
    if cuando is None or entonces is None:
        return [linea]
    partes = [
        linea[: cuando.start()],
        linea[cuando.start() : entonces.start()],
        linea[entonces.start() :],
    ]
    return [parte.strip() for parte in partes]


def _criterios(texto: str) -> list[str]:
    salida: list[str] = []
    for cruda in texto.splitlines():
        linea = cruda.strip()
        if not linea:
            continue
        palabra = _PALABRA.match(linea)
        if linea.lower().startswith("escenario") or (linea.endswith(":") and not palabra):
            salida += ["", f"**{_escapar(linea)}**", ""]
        elif linea[:2] in ("- ", "* "):
            salida.append(f"- {_escapar(linea[2:].strip())}")
        else:
            salida += [_con_palabra(parte) for parte in _partir_escenario(linea)]
    return salida


def _cita(texto: str) -> list[str]:
    return [
        f"> {_escapar(linea.strip())}" if linea.strip() else ">" for linea in texto.splitlines()
    ]


def _si_no(valor: Any) -> str:
    return SIN_DATO if valor is None else ("sí" if valor else "no")


def _plural(n: int, uno: str, varios: str) -> str:
    return f"{n} {uno if n == 1 else varios}"


def _numero_de_registro(id: str) -> int:
    ultimo = id.rsplit("-", 1)[-1]
    return int(ultimo) if ultimo.isdigit() else 0


def _linea_de_retrospectiva(retro: dict | None) -> str:
    """Empieza con `LINEA_RETROSPECTIVA`: esa línea no entra en la huella del archivo."""
    inicio = LINEA_RETROSPECTIVA.decode("utf-8")
    if retro is None:
        return f"{inicio} sin retrospectiva"
    if "ilegible" in retro:
        return f"{inicio} no se pudo leer el acta de la retrospectiva ({_celda(retro['ilegible'])})"
    total = retro["propuestas"]
    if not total:
        return f"{inicio} no quedó ninguna propuesta"
    aprobadas, descartadas = retro["aprobadas"], retro["descartadas"]
    partes = []
    if aprobadas:
        partes.append(_plural(aprobadas, "aprobada", "aprobadas"))
    if descartadas:
        partes.append(_plural(descartadas, "descartada", "descartadas"))
    pendientes = total - aprobadas - descartadas
    if pendientes:
        partes.append(_plural(pendientes, "pendiente", "pendientes"))
    linea = f"{inicio} {_plural(total, 'propuesta', 'propuestas')}: {', '.join(partes)}"
    return f"{linea} · [{DECISIONES}]({DECISIONES})" if retro["archivo"] else linea


def _datos(backlog: BacklogDeCadena) -> list[str]:
    estado = backlog.estado.replace("_", " ")
    lineas = ["## Datos", "", f"- **Cadena**: {backlog.cadena} ({estado}) · [resumen](resumen.md)"]
    for f in backlog.features:
        lineas.append(
            f"- **Feature**: {_celda(f.get('id'))} — {_celda(f.get('titulo'))} "
            f"(prioridad {_celda(f.get('prioridad'))})"
        )
    if not backlog.sprints:
        lineas.append("- **Sprint**: No se creó ningún sprint.")
    for sprint in backlog.sprints.values():
        lineas.append(
            f'- **Sprint**: {sprint.id} "{_celda(sprint.nombre)}", {_celda(sprint.inicio)} a '
            f"{_celda(sprint.fin)}, capacity {_celda(sprint.capacity)}, "
            f"comprometido {backlog.comprometido(sprint.id)}"
        )
        goal = _celda(sprint.sprint_goal) if sprint.sprint_goal else "sin goal registrado"
        lineas.append(f"- **Goal**: {goal}")
    lineas.append(_linea_de_retrospectiva(backlog.retrospectiva))
    return lineas


def _resumen(backlog: BacklogDeCadena) -> list[str]:
    lineas = ["## Resumen", ""]
    if not backlog.stories:
        return lineas + ["No hay stories en las actas de esta cadena."]
    lineas += [
        "| Story | Título | Estado | Story points | Prioridad | Sprint |",
        "|---|---|---|---|---|---|",
    ]
    for s in backlog.stories.values():
        lineas.append(
            f"| [{s.id}](#{s.id.lower()}) | {_celda(s.titulo)} | {_celda(s.estado)} | "
            f"{_celda(s.story_points)} | {_celda(s.prioridad)} | {_celda(s.sprint)} |"
        )
    return lineas


def _ficha(s: StoryReconstruida) -> list[str]:
    lineas = [
        f"## {s.id}",
        "",
        f"**{_escapar(' '.join(s.titulo.split())) if s.titulo else SIN_DATO}**",
        "",
        f"- **Estado**: {_celda(s.estado)} · **Story points**: {_celda(s.story_points)} · "
        f"**Prioridad**: {_celda(s.prioridad)} · **Sprint**: {_celda(s.sprint)}",
        f"- **Creada en**: {_celda(s.creada_en)} · **Lista en**: {_celda(s.lista_en)}",
        f"- **Datos sensibles**: {_si_no(s.informacion_sensible)} · **Riesgo**: "
        f"{_celda(s.riesgo)} · **Tipo**: {_celda(s.tipo)}",
    ]
    if s.asignada_a:
        lineas.append(f"- **Asignada a**: {_celda(s.asignada_a)}")
    if s.bloqueada:
        lineas.append(f"- **Bloqueada**: sí — {_celda(s.motivo_bloqueo)}")
    lineas += ["", "### Historia de usuario", ""]
    lineas += _cita(s.descripcion) if s.descripcion else ["Sin descripción en las actas."]
    lineas += ["", "### Criterios de aceptación", ""]
    lineas += (
        _criterios(s.criterios_aceptacion)
        if s.criterios_aceptacion
        else ["Sin criterios de aceptación en las actas."]
    )
    lineas += ["", "### Definition of Ready", ""]
    if s.dor:
        lineas += ["| Criterio | Cumplido | Motivo | Quién |", "|---|---|---|---|"]
        for numero in sorted(s.dor):
            d = s.dor[numero]
            quien = d.get("agente") or d.get("rol")
            lineas.append(
                f"| {numero} | {_si_no(d.get('cumplido'))} | {_celda(d.get('motivo'))} | "
                f"{_celda(quien)} |"
            )
        lineas.append("")
    else:
        lineas += ["Sin registros del DoR en las actas.", ""]
    if s.excepcion_dor:
        lineas.append(f"Excepción del DoR: sí — {_celda(s.motivo_excepcion_dor)}")
    else:
        lineas.append("Excepciones: ninguna.")
    lineas += ["", "### Riesgos, dependencias y action items", ""]
    if s.registros:
        for id in sorted(s.registros, key=_numero_de_registro):
            r = s.registros[id]
            lineas.append(
                f"- **{_celda(id)}** · {_celda(r.get('tipo'))} · {_celda(r.get('estado'))} · "
                f"responsable: {_celda(r.get('responsable'))} — {_celda(r.get('descripcion'))}"
            )
    else:
        lineas.append("Sin riesgos, dependencias ni action items registrados.")
    if s.rechazos:
        lineas += [
            "",
            "### Cambios rechazados",
            "",
            f"{_plural(s.rechazos, 'cambio rechazado', 'cambios rechazados')}.",
        ]
    return lineas


def _no_reconstruido(backlog: BacklogDeCadena) -> list[str]:
    if not backlog.faltan and not backlog.sin_creacion:
        return []
    lineas = ["## Lo que no se pudo reconstruir", ""]
    for numero, titulo, corrida in backlog.faltan:
        lineas.append(
            f"- No se pudo leer el acta del eslabón {numero} ({_celda(titulo)}): {corrida}."
        )
    for id in backlog.sin_creacion:
        lineas.append(
            f"- {id}: las actas no registran su creación; se muestra solo lo que se sabe de ella."
        )
    return lineas


def _pie(backlog: BacklogDeCadena) -> str:
    cuantos = (
        f"{_plural(backlog.aceptados, 'cambio aceptado', 'cambios aceptados')}, "
        f"{_plural(backlog.rechazados, 'rechazado', 'rechazados')}"
    )
    pie = (
        f"Reconstruido desde las actas de la cadena ({cuantos}). "
        "No incluye lo que se haya hecho en el tablero fuera de las ceremonias."
    )
    if backlog.no_mostrados:
        campos = ", ".join(sorted(backlog.desconocidos))
        cambios = _plural(
            backlog.no_mostrados,
            "cambio aceptado no se muestra",
            "cambios aceptados no se muestran",
        )
        pie += f" {cambios} (campo no reconocido: {campos})."
    return pie


def armar_backlog(backlog: BacklogDeCadena) -> str:
    """El `backlog.md` de la cadena (contrato en `specs/011-backlog-legible/contracts/`)."""
    lineas = [marca_ia(backlog.tramos), "", f"# Backlog: {backlog.cadena}", ""]
    lineas += _datos(backlog) + [""] + _resumen(backlog) + [""]
    for story in backlog.stories.values():
        lineas += _ficha(story) + [""]
    pendiente = _no_reconstruido(backlog)
    if pendiente:
        lineas += pendiente + [""]
    lineas += ["---", "", _pie(backlog)]
    texto = "\n".join(lineas) + "\n"
    return re.sub(r"\n{3,}", "\n\n", texto)


def escribir_backlog(
    carpeta: Path, ocultar: Callable[[str], str], estado: str | None = None
) -> int:
    """Reconstruye y escribe `backlog.md` en la carpeta de la cadena. Devuelve las stories."""
    backlog = reconstruir_backlog(carpeta, estado)
    escribir_documento(carpeta, BACKLOG_MD, armar_backlog(backlog), ocultar)
    return len(backlog.stories)
