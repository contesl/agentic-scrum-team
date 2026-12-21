# Implementation Plan: Cadena de preparación del sprint

**Branch**: `004-cadena-ceremonias` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/004-cadena-ceremonias/spec.md`; decisiones técnicas de
`docs/entradas-specs/004-cadena-plan.md`.

## Summary

Cuatro agendas nuevas (`fundamentos`, `story-writing`, `prioritization`, `planning`) que corre el
motor de la spec 003, y un **runner de cadena** (`ceremonia/cadena.py`) que corre dentro del SM los
ocho eslabones de `ceremonias/cadena.yaml`, uno tras otro, sin intervención del usuario. El motor
suma lo que falta para esas ceremonias, siempre garantizado por el código y no por el modelo:

- **contexto de los turnos** declarado en cada agenda y armado desde el tablero y la carpeta de la
  cadena (Feature, requerimientos, fundamentos, backlog, DoR faltante, compuerta, sprint), con
  límite de tamaño;
- dos tipos de paso: **documento** (el TA escribe los fundamentos técnicos, que se guardan y pasan
  a los eslabones siguientes) y **pull** (el Dev Team toma stories con una decisión estructurada
  que el motor valida contra la capacity antes de pedir que se registre);
- la **compuerta** calculada desde el tablero antes del Planning;
- el **máximo de stories nuevas** aplicado en el agente con metadata A2A, como `sin_consultas`.

La cadena guarda su estado en `actas/<id_cadena>/cadena.json` después de cada eslabón, así se
puede **cortar y continuar** otro día (la cuota gratuita es diaria). Deja un **acta de la cadena**
(`resumen.md` + `cadena.json`) con la evolución del backlog, la compuerta, el sprint, lo pendiente
y los tramos. Comando: `uv run python -m equipo cadena iniciar --requerimientos <archivo> |
continuar | descartar | --detener`.

## Technical Context

**Language/Version**: Python 3.13 (uv)

**Primary Dependencies**: sin dependencias nuevas (research R1): `a2a-sdk`, `mcp`, `pyyaml`, las de
las specs 002 y 003.

**Storage**: archivos en `actas/` (ya en `.gitignore`): `actas/<id_cadena>/cadena.json`,
`resumen.md`, `requerimientos.md`, `fundamentos.md` y una subcarpeta por corrida de eslabón con el
acta de la spec 003. Escritura atómica con reintentos (spec 003 R7). El tablero (SQLite, spec 001)
no cambia.

**Testing**: pytest con el proveedor falso (principio VI, nivel a): configuración, agendas,
contexto, motor (documento, pull, compuerta, máximos, fallidos seguidos), runner (cortes y
continuación), comando, acta, punta a punta con los seis agentes y guiones. Marcador `lento` para
separar los tests que levantan servidores (research R21).

**Target Platform**: PC Windows del usuario (CMD/PowerShell), todo en `127.0.0.1`.

**Project Type**: servicios locales (agentes A2A) + comandos de terminal.

**Performance Goals**: el comando responde con el id en menos de 5 segundos; la cadena sigue en
segundo plano. La duración la define el modelo; el costo se acota en turnos y en máximos de
stories (400 a 820 pedidos con los valores por defecto, research R20).

**Constraints**: el motor y el runner no escriben en el tablero (solo leen como `sm`). Todo lo que
el resumen dice de stories y sprint sale del tablero. Una sola cosa corriendo en el SM (cadena o
ceremonia). Entrada fija por corrida (copia de requerimientos y de la configuración). Sin secretos
en actas. `ceremonia/` no importa `tablero.almacen*` ni `tablero.servicio`. UTF-8 y español.

**Scale/Scope**: 8 eslabones, 6 agentes, 1 Feature (el experimento), hasta 6 stories nuevas por
Story Writing, 4 por Refinement, capacity 24.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio / sección | Cómo lo cumple el plan | Estado |
| --- | --- | --- |
| I. Agentes independientes, protocolos estándar (NO NEGOCIABLE) | Turnos por A2A; lecturas del tablero por MCP. La cadena es configuración (`cadena.yaml`, `facilita` del SM), no un programa por rol. El límite de stories nuevas viaja como metadata A2A y lo aplica el programa genérico de agente | ✅ |
| II. Permisos por rol, impuestos por el sistema (NO NEGOCIABLE) | El motor no escribe: pide a cada agente que registre (sprint y goal el SM; asignar e Committed el Dev Team; prioridad y estados el PO) y el tablero valida el rol. Verificado en `tablero/servicio.py` que el sprint goal es solo del SM (research R13); no se cambian reglas del tablero | ✅ |
| III. Proceso fijo, decisiones libres | Agendas y cadena como datos validados; eslabones y pasos en orden fijo; timebox en turnos (ajustable por eslabón). Decisiones estructuradas validadas antes de aplicarse: `Tomo: US-n` del pull contra capacity, estado y story points (R6); líneas de decisión de Prioritization (R14) | ✅ |
| IV. Sala limpia (NO NEGOCIABLE) | Agendas, `cadena.yaml` y conocimiento nuevo solo describen proceso; los cubre el test de términos del dominio. Tests, guiones y el recorrido usan una Feature y requerimientos de prueba propios. Los requerimientos del experimento entran como archivo de `experimento/` en la corrida real | ✅ |
| V. Trazabilidad | Cada eslabón deja su acta con el nombre y formato de la spec 003, dentro de la carpeta de su cadena (R18), como lo prevé la constitución 1.1.1, más el acta de la cadena con tramos, proveedor y modelo. Enmascarado de secretos en actas, resumen y documento | ✅ (ver nota) |
| VI. Dos niveles de prueba | Nivel a con el proveedor falso; cada FR con al menos un test. Un único proveedor y modelo por corrida: se registra por tramo y el resumen avisa si cambia. Nivel b: spec 005 | ✅ |
| VII. Simple y por etapas | Reutiliza el motor; dos tipos de paso nuevos justificados (R5, R6); funciones y dataclasses. Fuera de alcance: Daily, Review, Retro, ejecución del sprint, PI Planning. Cambios en specs 002 y 003 aditivos y con valores por defecto: sus tests siguen en verde | ✅ |
| VIII. Seguridad y costo | Máximos de stories, límites de turnos por eslabón, `MAX_CARACTERES_CONTEXTO`, corte por turnos fallidos seguidos para no gastar la cuota en vacío, continuación al día siguiente. Estimación de pedidos en el quickstart | ✅ |
| Idioma y codificación | Código en español sin acentos; estados en inglés; actas en español y UTF-8 | ✅ |
| Flujo de trabajo | Sin dependencias nuevas; rama propia; la prueba con Gemini la corre el usuario | ✅ |

**Nota (V)**: la constitución 1.1.1 (enmienda PATCH del 2026-12-05) establece que las ceremonias
que corren dentro de una cadena dejan su acta dentro de `actas/<id_cadena>/`, junto con el resumen
de la cadena, y que una ceremonia suelta sigue en `actas/<id>/`. El plan hace exactamente eso: cada
eslabón conserva su carpeta `<AAAA-MM-DD_HH-MM-SS>_<ceremonia>/` con el formato de la spec 003,
dentro de la de su cadena.

**Resultado del gate (pre-research)**: sin violaciones. **Re-check post-diseño**: sin cambios; el
diseño mantiene al motor sin escritura en el tablero, la agenda y la cadena como único origen del
orden, y el resultado tomado del tablero.

## Project Structure

### Documentation (this feature)

```text
specs/004-cadena-ceremonias/
├── plan.md              # este archivo
├── research.md          # decisiones R1 a R23
├── data-model.md        # configuración, agenda, corrida, estado de la cadena
├── quickstart.md        # pruebas, prueba final y cuota estimada
├── contracts/
│   ├── cadena-yaml.md   # formato y validación de ceremonias/cadena.yaml
│   ├── agenda.md        # campos y tipos de paso nuevos; agendas nuevas
│   ├── a2a-cadena.md    # metadata cadena, contexto de los turnos, pull, max_stories_nuevas
│   ├── comando-cadena.md # equipo cadena: argumentos, salida, códigos
│   └── acta-cadena.md   # carpeta, cadena.json, resumen.md
├── checklists/
│   └── requirements.md
└── tasks.md             # /speckit-tasks (no lo crea este comando)
```

### Source Code (repository root)

```text
ceremonia/
├── agenda.py            # + criterio features, contexto, segunda_vuelta, titulo,
│                        #   max_stories_nuevas; tipos documento y pull
├── motor.py             # + contexto en los turnos, paso documento, paso pull,
│                        #   máximo de stories nuevas, fallidos seguidos, resultados sin por_story,
│                        #   motivo de Dropped; Tablero suma lecturas (features, sprints, resumen)
├── contexto.py          # NUEVO: arma los bloques de contexto y aplica el límite
├── compuerta.py         # NUEVO: cálculo de la compuerta y de la capacity
├── acta.py              # + campos nuevos de Corrida y ResultadoStory; secciones nuevas;
│                        #   cerrar_actas_en_curso recursivo
├── cadena.py            # NUEVO: carga/validación de cadena.yaml, runner, estado, continuación
├── acta_cadena.py       # NUEVO: cadena.json + resumen.md (escritura atómica, sin secretos)
└── facilitador.py       # separa preparar/correr; metadata 'cadena'; una tarea en curso
                         #   (ceremonia o cadena); cierra cadenas en curso al arrancar

ceremonias/
├── cadena.yaml          # NUEVO
├── fundamentos.yaml     # NUEVO
├── story-writing.yaml   # NUEVO
├── prioritization.yaml  # NUEVO
└── planning.yaml        # NUEVO

roles/<rol>/conocimiento/  # NUEVO: fundamentos-, story-writing-, prioritization-, planning-<rol>.md
roles/sm/agente.yaml       # facilita: + fundamentos, story-writing, prioritization, planning, cadena

agente/
├── servidor_a2a.py      # + metadata cadena, requerimientos, requerimientos_archivo,
│                        #   max_stories_nuevas
├── bucle.py             # + Pedido.max_stories_nuevas y su aplicación a crear_story
└── entorno.py           # + MAX_CARACTERES_CONTEXTO

equipo/__main__.py       # + subcomando 'cadena' y su avance

scripts/
├── recorrido_cadena.py  # NUEVO: prueba final del usuario
└── datos/               # NUEVO: feature-prueba.md, requerimientos-prueba.md (propios)

tests/
├── conftest.py          # + marcador 'lento' por nombre de archivo
├── test_cadena_config.py, test_agendas_cadena.py, test_contexto.py,
├── test_motor_cadena.py, test_cadena.py, test_cadena_comando.py,
├── test_cadena_punta_a_punta.py      # NUEVOS
└── guiones/cadena.yaml               # NUEVO: guion del modelo falso para la cadena

pyproject.toml           # + marcador 'lento' registrado
.env.example             # + MAX_CARACTERES_CONTEXTO
```

**Structure Decision**: todo lo nuevo en el paquete `ceremonia/`, con las convenciones de la spec
003. El motor sigue recibiendo por parámetro las funciones para hablar y leer el tablero (sin red
en sus tests); `contexto.py` y `compuerta.py` son funciones puras sobre lo leído; `cadena.py`
recibe la función que corre un eslabón, así el runner se prueba con ceremonias simuladas.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
| --- | --- | --- |
| Dos tipos de paso nuevos (`documento`, `pull`) además de los cinco de la spec 003 (spec FR-009 pide justificarlo) | El documento no es un turno de conversación: se guarda y pasa a otras ceremonias. El pull necesita validar cada decisión contra la capacity antes de que se aplique, porque el tablero no lo impide y una story en Committed no se puede sacar del sprint | Usar una exposición y leer el documento del acta → frágil y sin lugar claro; usar una discusión libre para el pull → no garantiza comprometido ≤ capacity (FR-030) |
| Metadata A2A nueva `max_stories_nuevas` en el agente (spec 002) | FR-021 pide rechazar las stories por encima del máximo; ni el motor ni el tablero pueden bloquear una llamada MCP del agente | Límite en el tablero → cambia la spec 001; crear en dos turnos → duplica pedidos |
