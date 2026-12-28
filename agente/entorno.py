"""Lectura y validación de .env. Solo se lee el archivo, no el entorno del sistema (R11)."""

import math
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PROVEEDORES = ("falso", "ollama", "compatible", "claude")
ESFUERZOS = ("low", "medium", "high", "xhigh", "max", "ninguno")
MAX_TOKENS_POR_DEFECTO = {"falso": 4096, "ollama": 4096, "compatible": 4096, "claude": 16000}


class ErrorConfiguracion(Exception):
    """Problemas de configuración, cada uno con el archivo o la variable que hay que corregir."""

    def __init__(self, problemas: list[str]):
        super().__init__("\n".join(problemas))
        self.problemas = problemas


@dataclass(frozen=True)
class Entorno:
    modelo_proveedor: str
    modelo_guion: str | None
    ollama_url: str
    ollama_modelo: str
    ollama_razonamiento: bool
    ollama_contexto: int
    compatible_url: str
    compatible_modelo: str | None
    compatible_api_key: str | None = field(repr=False)
    compatible_contexto: int
    claude_modelo: str
    claude_esfuerzo: str
    anthropic_api_key: str | None = field(repr=False)
    max_llamadas_herramientas: int
    max_tokens_respuesta: int
    max_profundidad_consultas: int
    tiempo_maximo_modelo: float
    tiempo_maximo_consulta: float
    tiempo_maximo_mensaje: float
    tiempo_maximo_arranque: float
    tiempo_maximo_turno: float
    max_caracteres_conocimiento: int
    max_caracteres_contexto: int
    max_entradas_historial: int
    clave_tablero: str | None = field(default=None, repr=False)  # spec 008
    clave_a2a: str | None = field(default=None, repr=False)  # spec 012

    @property
    def secretos(self) -> list[str | None]:
        """Lo que no puede aparecer en respuestas, terminal ni logs."""
        return [
            self.compatible_api_key,
            self.anthropic_api_key,
            self.clave_tablero,
            self.clave_a2a,
        ]


# --- validadores: devuelven el valor convertido o levantan ValueError con lo que se espera ---


def _texto(valor: str) -> str:
    return valor


def _opcion(*opciones: str) -> Callable[[str], str]:
    def validar(valor: str) -> str:
        if valor not in opciones:
            raise ValueError(f"valores válidos: {', '.join(opciones)}")
        return valor

    return validar


def _si_no(valor: str) -> bool:
    return _opcion("si", "no")(valor) == "si"


def _entero(minimo: int) -> Callable[[str], int]:
    def validar(valor: str) -> int:
        esperado = f"tiene que ser un número entero, {minimo} o más"
        try:
            numero = int(valor)
        except ValueError:
            raise ValueError(esperado) from None
        if numero < minimo:
            raise ValueError(esperado)
        return numero

    return validar


def _segundos(valor: str) -> float:
    esperado = "tiene que ser una cantidad de segundos mayor que 0"
    try:
        segundos = float(valor)
    except ValueError:
        raise ValueError(esperado) from None
    if not math.isfinite(segundos) or segundos <= 0:
        raise ValueError(esperado)
    return segundos


def _url(valor: str) -> str:
    if not valor.startswith(("http://", "https://")):
        raise ValueError("tiene que empezar con http:// o https://")
    return valor.rstrip("/")


# Nombre → (valor por defecto, validador). El campo de Entorno es el nombre en minúsculas.
# MAX_TOKENS_RESPUESTA sin valor depende del proveedor: ver MAX_TOKENS_POR_DEFECTO.
VARIABLES: dict[str, tuple[Any, Callable[[str], Any]]] = {
    "MODELO_PROVEEDOR": ("ollama", _opcion(*PROVEEDORES)),
    "MODELO_GUION": (None, _texto),
    "OLLAMA_URL": ("http://127.0.0.1:11434", _url),
    "OLLAMA_MODELO": ("qwen3:8b", _texto),
    "OLLAMA_RAZONAMIENTO": (True, _si_no),
    "OLLAMA_CONTEXTO": (16384, _entero(1)),
    "COMPATIBLE_URL": ("https://generativelanguage.googleapis.com/v1beta/openai", _url),
    "COMPATIBLE_MODELO": (None, _texto),
    "COMPATIBLE_API_KEY": (None, _texto),
    "COMPATIBLE_CONTEXTO": (32768, _entero(1)),
    "CLAUDE_MODELO": ("claude-opus-5-5", _texto),
    "CLAUDE_ESFUERZO": ("medium", _opcion(*ESFUERZOS)),
    "ANTHROPIC_API_KEY": (None, _texto),
    "MAX_LLAMADAS_HERRAMIENTAS": (10, _entero(1)),
    "MAX_TOKENS_RESPUESTA": (None, _entero(1)),
    "MAX_PROFUNDIDAD_CONSULTAS": (2, _entero(0)),
    "TIEMPO_MAXIMO_MODELO": (300.0, _segundos),
    "TIEMPO_MAXIMO_CONSULTA": (600.0, _segundos),
    "TIEMPO_MAXIMO_MENSAJE": (1800.0, _segundos),
    "TIEMPO_MAXIMO_ARRANQUE": (60.0, _segundos),
    "TIEMPO_MAXIMO_TURNO": (600.0, _segundos),
    "MAX_CARACTERES_CONOCIMIENTO": (12000, _entero(1)),
    "MAX_CARACTERES_CONTEXTO": (24000, _entero(1)),
    "MAX_ENTRADAS_HISTORIAL": (6, _entero(1)),
}


def leer_env(ruta: Path) -> dict[str, str]:
    """Pares CLAVE=valor del archivo; vacío si no existe. Ignora comentarios y otras líneas."""
    if not ruta.is_file():
        return {}
    variables = {}
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = (parte.strip() for parte in linea.split("=", 1))
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
            valor = valor[1:-1]
        variables[clave] = valor
    return variables


def cargar_entorno(raiz: Path) -> Entorno:
    leidas = leer_env(raiz / ".env")
    problemas = []
    valores = {}
    for nombre, (por_defecto, validar) in VARIABLES.items():
        leido = leidas.get(nombre, "")
        valores[nombre] = por_defecto
        if not leido:
            continue
        try:
            valores[nombre] = validar(leido)
        except ValueError as error:
            problemas.append(f"{nombre} en .env no es válida ({leido!r}): {error}.")

    proveedor = valores["MODELO_PROVEEDOR"]
    if valores["MAX_TOKENS_RESPUESTA"] is None:
        valores["MAX_TOKENS_RESPUESTA"] = MAX_TOKENS_POR_DEFECTO[proveedor]
    if proveedor == "falso" and not valores["MODELO_GUION"]:
        problemas.append("Falta MODELO_GUION en .env: el modelo falso necesita un guion.")
    if proveedor == "claude" and not valores["ANTHROPIC_API_KEY"]:
        problemas.append("Falta ANTHROPIC_API_KEY en .env: el proveedor claude la necesita.")
    if proveedor == "compatible":
        problemas += [
            f"Falta {nombre} en .env: el proveedor compatible la necesita."
            for nombre in ("COMPATIBLE_MODELO", "COMPATIBLE_API_KEY")
            if not valores[nombre]
        ]
    contexto = {"ollama": "OLLAMA_CONTEXTO", "compatible": "COMPATIBLE_CONTEXTO"}.get(proveedor)
    if contexto and valores[contexto] <= valores["MAX_TOKENS_RESPUESTA"]:
        problemas.append(
            f"{contexto} ({valores[contexto]}) en .env tiene que ser mayor que "
            f"MAX_TOKENS_RESPUESTA ({valores['MAX_TOKENS_RESPUESTA']})."
        )
    if problemas:
        raise ErrorConfiguracion(problemas)
    return Entorno(**{nombre.lower(): valor for nombre, valor in valores.items()})
