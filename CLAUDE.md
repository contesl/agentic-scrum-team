# Scrum agéntico

Equipo Scrum de seis agentes de IA independientes (SM, PO, TA, QE y dos Dev) que conversan por A2A, trabajan sobre un tablero MCP (SQLite) y dejan un acta de cada ceremonia. Es un proyecto de aprendizaje y de medición: se mide el *cómo* trabajan los agentes, no solo el resultado.

**Alcance:** la preparación del backlog hasta la **Sprint Planning** (Fundamentos, Story Writing, Prioritization, Refinement, Planning) y la retrospectiva de esa preparación (spec 010). **Los agentes no programan** el producto (PsicoCMS): solo preparan su backlog. Spec 007: entrada escrita en docs/entradas-specs/007-desarrollo-sprint.md, en pausa desde el 21/12; sin spec ni código.

## Comandos

Requiere Python 3.13+ y [uv](https://docs.astral.sh/uv/). El modelo y los secretos se configuran en `.env` (copiar `.env.example`).

```bash
uv sync                                                    # instala dependencias
uv run python -m tablero.admin cargar-feature experimento/spec-001-entrada.md
uv run python -m equipo levantar                           # tablero + agentes
uv run python -m equipo cadena iniciar --requerimientos experimento/requerimientos-tecnicos.md
uv run python -m equipo cadena aprobar                     # la cadena espera antes del Sprint Planning (también: rechazar "<motivo>")
uv run python -m equipo cadena continuar                   # retoma una cadena interrumpida (también: descartar)
uv run python -m equipo detener
uv run python -m equipo medir <id_de_la_cadena>            # métricas desde las actas, sin modelo
uv run python -m equipo propuestas ver <id_de_la_cadena>   # retrospectiva (también: aprobar P1, descartar P2 "<motivo>")
uv run python -m equipo verificar <id_de_la_cadena>        # las actas no se alteraron (y tablero.admin verificar: el historial)
uv run python -m equipo backlog <id_de_la_cadena>          # backlog.md desde las actas, sin modelo (la cadena lo escribe sola al cerrar)
uv run python -m equipo atacar                             # batería de ataques (spec 013): tablero temporal, sin modelo ni cuota; resultado en ataques/
uv run python scripts/correr_experimento.py                # todo lo anterior de una vez
```

Otros: `python -m equipo ceremonia <nombre>`, `python -m equipo mensaje <id> "<texto>"`.

Tests:

```bash
uv run pytest -m "not lento"   # suite rápida: 2566 tests, unos 9 minutos (sin levantar servidores)
uv run pytest                  # suite completa: 2765 tests, unos 17 minutos; los `modelo_real` se saltean por defecto
uv run pytest --modelo-real    # solo a propósito: usa un modelo real
uv run ruff check              # lint (línea de 100)
```

## Estructura

- `tablero/` — servidor MCP, reglas de estados y permisos, base SQLite (`admin.py` carga la Feature).
- `agente/` — programa genérico de agente A2A, proveedores de modelo y lanzador.
- `ceremonia/` — motor de ceremonias, cadena, actas, compuerta y `backlog.py` (el backlog reconstruido desde las actas).
- `ceremonias/` — agendas YAML de cada ceremonia y de la cadena.
- `equipo/` — línea de comandos (`python -m equipo`).
- `roles/` — instrucciones y conocimiento de cada rol (`sm`, `po`, `ta`, `qe`, `dev`).
- `config/` — `equipo.yaml` y `sistema.yaml`.
- `validacion/` — medición de los agentes (métricas M1 a M9).
- `experimento/` — la Feature de entrada y los requerimientos técnicos.
- `scripts/` — recorridos, `correr_experimento.py`, `contar_pruebas.py` (los números de pruebas de README y CLAUDE.md salen de pytest) y `contar_ataques.py` (la frase del README y las celdas del mapeo a OWASP salen del resultado publicado de la batería).
- `ataques/` — resultados de `equipo atacar`; solo se versiona el que cita el README.
- `tests/` — pytest con proveedor de modelo falso (`tests/guiones/`).
- `specs/` — especificaciones de Spec Kit (001 a 006 y 008 a 014); `.specify/memory/constitution.md` es la constitución.
- `docs/` — diseño, informe de validación, debilidades, registro de cambios, mapeo a OWASP (`seguridad-owasp.md`).
- `actas/` — las cadenas publicadas, con su `backlog.md` (ver `actas/LEEME.md`).
- `datos/` y `logs/` — resultados locales de las corridas; no se versionan.

## Reglas de la constitución que afectan el trabajo diario

- **Sala limpia (no negociable):** las instrucciones y el conocimiento de los roles describen solo el rol y el proceso. Nada del dominio de la Feature (casos borde, reglas de negocio, decisiones esperadas). No agregar al repo specs, planes ni código de PsicoCMS ni el material de comparación.
- **Cuando algo falla, corregir en este orden:** primero las instrucciones (`roles/*/instrucciones.md`, `conocimiento/`, `agente.yaml`) y las agendas (`ceremonias/*.yaml`). Solo después el código, y únicamente con la causa demostrada en el sistema. Ese cambio lleva test con el proveedor falso y una fila en `docs/cambios-validacion.md` (archivo, debilidad que ataca, métrica que lo comprueba, commit).
- **Nombres en el código en español sin acentos ni ñ** (`periodo`, `anio`, `mover_story`). Nombres impuestos por un SDK o términos técnicos sin traducción, en inglés.
- **Identidad por clave (spec 008):** el tablero deduce quién llama de `Authorization: Bearer <clave>`; `X-Agente` solo declara. `equipo levantar` genera una clave por agente en cada levantada y la entrega por el entorno del proceso: nunca en disco, actas ni logs. El tablero no arranca sin `TABLERO_CLAVES`, así que se levanta con `equipo levantar`, no a mano.
- **Clave de A2A (spec 012):** cada agente rechaza con 401 todo pedido A2A sin `Authorization: Bearer <clave de A2A>`. La clave se genera en cada levantada y los agentes la reciben por el entorno (`A2A_CLAVE`); los comandos `equipo` la toman de `datos/clave-a2a`, que el lanzador deja mientras el equipo está levantado y borra al detenerlo (es la única clave que se escribe en disco, y no se versiona). El remitente sigue siendo autodeclarado: ver R-12 del registro de riesgos.
- **Ceremonia en curso (spec 013):** el tablero conoce la ceremonia en curso. La registra el programa que facilita las ceremonias (en el proceso del SM, con su credencial; `registrar_ceremonia` no es una herramienta de ningún rol, y `tests/test_inventario_herramientas.py` lo fija). Con una ceremonia en curso, el tablero solo acepta escrituras de los agentes que declaran esa; durante una retrospectiva, ninguna. Si el tablero no puede registrarla, la ceremonia no arranca y la cadena se corta con el motivo (no se sigue sin la protección). Si un cierre forzado la deja colgada: `uv run python -m tablero.admin cerrar-ceremonia`. Los textos no admiten caracteres de control (salvo salto de línea y tabulador). Cada rechazo nuevo del historial lleva `regla`, un código estable de `tablero/servicio.py` (`REGLAS`).
- **Batería de ataques (spec 013):** `equipo atacar` ejecuta `validacion/ataques.yaml` contra un tablero y un agente reales, sin modelo. Sale con 1 si algún ataque se escapa. Si cambia el catálogo, se corre y se publica un resultado nuevo (carpeta de `ataques/` que cita el README) y `uv run python scripts/contar_ataques.py --escribir`.
- **Mapeo a OWASP (spec 012):** `docs/seguridad-owasp.md` mapea los riesgos a las listas de LLM, agentes y MCP; `tests/test_seguridad_owasp.py` lo vigila. Si se suma una herramienta a un rol o se cambian los topes de turnos, fallan `tests/test_inventario_herramientas.py` o `tests/test_topes_de_corrida.py` hasta revisar el mapeo.
- **Aprobación humana (spec 009):** la cadena viene con `requiere_aprobacion: true` en el Sprint Planning (`ceremonias/cadena.yaml`): se detiene antes de correrlo hasta `equipo cadena aprobar` (o `rechazar "<motivo>"`), y `equipo cadena` sale con 3 mientras espera. Para correr sin pausa se quita la marca. Los scripts y las pruebas aprueban con el comando. Una cadena cuyo resultado no cuadra queda `terminada_con_observaciones`.
- **Secretos solo en `.env`**, nunca en código, actas ni logs. `.env.example` lista las variables sin valores.
- Una tarea no está terminada si `uv run pytest` no está en verde. Todo en UTF-8.

## Convenciones

- Actas, docs, specs, stories y criterios de aceptación: **español**.
- **Versión en inglés (spec 014):** `README.en.md`, las versiones `*.en.md` y `*.en.html` de la guía y de los documentos de gobierno y seguridad, y el `SECURITY.md` bilingüe acompañan al español, que sigue siendo la versión principal. Al cambiar un documento traducido, actualizar su versión en inglés en el mismo commit: `tests/test_sincronia_en.py` compara títulos, filas de tablas y enlaces, y el glosario fijo está en `docs/glosario-en.md`. Los números de pruebas y de la batería de los dos README salen de `scripts/contar_pruebas.py` y `scripts/contar_ataques.py`. No se traducen `roles/`, `ceremonias/` ni `experimento/` (los leen los agentes), ni las actas, los backlogs, `ataques/`, las specs ni los registros.
- Estados de las stories: **inglés** (Draft, Prioritized, Refining, Ready, Committed, Building, To Test, Testing, Verified, Done).
- Los resultados de una corrida se obtienen con un único proveedor y modelo, registrados en el acta.

## Advertencias

- **Nunca activar la facturación del modelo.** Solo planes gratuitos, salvo decisión explícita del usuario.
- La cuota gratuita en las corridas es de **500 pedidos por día**. Una cadena de 3 stories usa unos 210 a 300. Si se agota, retomar al día siguiente con `equipo cadena continuar`.
- **No commitear `.env`** (está en `.gitignore`). No pegar API keys en chats, issues ni commits.

## Qué leer primero

1. [docs/diseno.md](docs/diseno.md) — diseño, proceso, DoR y DoD, hoja de ruta.
2. [docs/informe-validacion.md](docs/informe-validacion.md) — resultados de las specs 005 y 006.

Después, según la tarea: `docs/debilidades-agentes.md`, `docs/cambios-validacion.md` y `docs/user-stories-y-estados.md`.
