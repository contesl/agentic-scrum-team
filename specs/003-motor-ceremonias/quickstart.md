# Quickstart: Motor de ceremonias y Backlog Refinement

Cómo comprobar que la spec 003 funciona. Contratos: `contracts/`. Modelo: `data-model.md`.

## 0. Requisitos

- Lo de las specs 001 y 002 funcionando (`uv sync`, `.env` copiado de `.env.example`).
- Variables nuevas en `.env` (pueden quedar vacías para usar el valor por defecto):
  `TIEMPO_MAXIMO_TURNO` (600) y `MAX_CARACTERES_CONOCIMIENTO` (12000).

## 1. Tests del software (proveedor falso)

```text
uv run pytest
```

Resultado esperado: todo en verde, incluidos los tests de las specs 001 y 002. Los de esta spec:
`test_agenda`, `test_motor`, `test_acta`, `test_ceremonia_comando`,
`test_ceremonia_punta_a_punta` y `test_conocimiento` (research R13).

## 2. Validaciones sin modelo

| Qué | Cómo | Resultado esperado |
|---|---|---|
| Ceremonia inexistente | `uv run python -m equipo ceremonia retro` | `La ceremonia 'retro' no existe. Ceremonias disponibles: refinement.` Código 1, sin acta |
| Equipo apagado | `uv run python -m equipo ceremonia refinement` sin levantar | Aviso de que el Scrum Master no está levantado. Código 1 |
| Agenda rota | Cambiar un `tipo` en una copia de `ceremonias/refinement.yaml` | No arranca; el mensaje dice archivo, paso y qué corregir |
| Facilitar a otro agente | Lo cubre `test_ceremonia_comando` (el comando siempre le habla al SM) | `Solo el Scrum Master facilita ceremonias.` |

## 3. Ceremonia con el proveedor falso

Conviene hacerlo en una carpeta aparte (copia de `config/`, `roles/`, `ceremonias/` y
`tests/guiones/`), para no tocar el tablero ni las actas de verdad.

```text
# .env
MODELO_PROVEEDOR=falso
MODELO_GUION=tests/guiones/refinement.yaml
```

1. Preparar un tablero con una Feature de prueba propia y **dos stories en Prioritized, US-1 y US-2**
   (el guion las espera con esos ids). `tablero.admin` no crea stories: se pueden pedir al PO con
   un modelo real, o sembrarlas con un script como los de `tests/conftest.py`
   (`sembrar_feature`, `sembrar_story`). Textos propios, nunca los del experimento.
2. `uv run python -m equipo levantar` (en una terminal).
3. En otra: `uv run python -m equipo ceremonia refinement --stories 1`.

Resultado esperado (verificado el 2026-12-05, en unos 7 segundos):

- `Ceremonia iniciada: <id>` y el avance paso por paso: 8 pasos, con la estimación divergente
  (Dev Ana 2, Dev Bruno 8), la discusión, la re-estimación y el registro de 8 story points.
- Al final: `terminada: completa (45 de 60 turnos)`, `US-1: Ready (8 story points)`
  y `No tratadas: US-2`. Código de salida 0.
- `actas/<id>/acta.md` y `acta.json` con todas las secciones de `contracts/acta.md`. En "Cambios en
  el tablero" aparecen los cambios de los seis agentes y el rechazo del intento de Dev Bruno de
  pasar la story a Ready antes de completar el DoR.
- Cada respuesta del guion se usa una sola vez: para repetir, hay que volver a levantar el equipo y
  volver a sembrar el tablero (la corrida cambió el estado de las stories). Con eso, los pasos y
  turnos salen en el mismo orden (SC-002; también lo verifica `test_motor`).

**Interrupción** y **sin candidatas**: con el modelo falso la ceremonia termina en segundos, así que
detenerla a mano es difícil; lo verifican `test_ceremonia_comando` (`--detener`, apagado del SM,
acta en curso al arrancar) y `test_motor` (sin candidatas). Con un modelo real:
`uv run python -m equipo ceremonia --detener` durante una corrida deja el acta `interrumpida` con el
motivo, y un tablero sin stories en Prioritized ni Refining termina `sin_candidatas`.

## 4. Prueba final del usuario (Gemini, plan gratuito)

La corre el usuario; Claude Code no la ejecuta.

```text
# .env
MODELO_PROVEEDOR=compatible
COMPATIBLE_MODELO=<un modelo Flash del plan gratuito>
COMPATIBLE_API_KEY=<tu key de AI Studio>

uv run python scripts/recorrido_ceremonia.py
```

El script:

1. Guarda una copia del tablero y lo reinicia.
2. Carga una Feature de prueba propia (no la del experimento).
3. Le pide al PO que cree y apruebe 2 stories.
4. Dispara `equipo ceremonia refinement --stories 1` y muestra el avance.
5. Al final verifica y muestra: acta creada con todos los pasos; al menos un criterio del DoR
   registrado; cada story discutida en Ready o en Refining con lo faltante;
   sin secretos en el acta (busca la API key en los dos archivos).

## 5. Cuota estimada (plan gratuito)

Cuenta aproximada (research R15), para elegir `--stories`:

| Qué | Turnos | Pedidos al modelo |
|---|---|---|
| Un turno | 1 | 1 a 3 (uno más por cada vuelta de herramientas), más los de las consultas |
| Presentación + ajuste + cierre | 8 a 14 | 15 a 30 |
| Un bloque de story típico | 23 a 37 | 50 a 80 |
| Refinement de 1 story | 31 a 45 | 60 a 100 |
| Refinement de 3 stories (tope de 60 turnos) | hasta 60 | 120 a 180 |

**SC-008** pide que un Refinement de **1 story** entre en la cuota diaria del plan gratuito: es lo
que hace la prueba final (`--stories 1`, 60 a 100 pedidos). Un Refinement de **3 stories** (el máximo
por defecto) usaría unos 120 a 180 pedidos: puede no entrar en la cuota diaria de algunos modelos
gratuitos; conviene correrlo solo después de revisar el límite diario del modelo elegido.

Los seis agentes comparten la cuota del proyecto de AI Studio. Los límites por minuto los absorben
los reintentos de la spec 002 (la corrida se alarga); el límite diario corta la corrida (los turnos
quedan `sin_respuesta`). Revisar los límites vigentes del modelo elegido en AI Studio antes de
correr más de una story.
