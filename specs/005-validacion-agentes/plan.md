# Implementation Plan: Validación y endurecimiento de los agentes

**Branch**: `005-validacion-agentes` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/005-validacion-agentes/spec.md`; decisiones técnicas de
`docs/entradas-specs/005-validacion-plan.md`, verificadas contra el código (ver [research.md](research.md)).

## Summary

Cuatro pasos sobre lo que ya existe (specs 001 a 004), sin agentes ni protocolos nuevos:

1. **Medir**: paquete `validacion/` y comando `equipo medir` que leen las actas de una cadena y
   calculan las métricas M1 a M7 sin ningún modelo (`metricas.json` y `metricas.md`), y comparan
   corridas con rangos cuando hay repeticiones.
2. **Clasificar**: `docs/debilidades-agentes.md` con dónde se corrige, qué se cambia, métrica,
   valor antes y meta de cada debilidad (D1 a D19); `docs/cambios-validacion.md` con una fila por
   cambio.
3. **Corregir**: primero instrucciones, conocimiento y agendas (solo proceso, con un test de sala
   limpia); el código solo donde la causa está demostrada: contexto del turno (recorte, bloque
   `cerradas`, `MAX_CARACTERES_CONTEXTO`), historial de `ver_story` acotado en el agente, y la
   segunda ronda del planning poker ante cualquier diferencia.
4. **Comprobar**: `scripts/correr_experimento.py` para volver a correr la cadena con la misma entrada
   y el mismo modelo, dos veces por versión si la cuota alcanza, y el informe antes/después.

Dos hallazgos de la verificación cambian la entrada (research R4, R7, R9): el tope de stories nuevas
(D14) ya es por corrida, así que no es un defecto; y los datos de prueba no pueden ser las actas de la
corrida 1, porque llevan texto del dominio del experimento.

## Technical Context

**Language/Version**: Python 3.13 (uv)

**Primary Dependencies**: sin dependencias nuevas (research R1): biblioteca estándar para leer actas,
calcular similitud de palabras y escribir informes; `pyyaml`, `a2a-sdk`, `mcp` ya están.

**Storage**: archivos. `actas/<id_cadena>/metricas.json`, `metricas.md`, `comparacion.json`,
`comparacion.md` (escritura atómica con reintentos, como las actas de la 003). Campo nuevo `codigo` en
`cadena.json`. El tablero (SQLite) no cambia.

**Testing**: pytest con el proveedor falso (principio VI a): lector, métricas con actas sintéticas y la
corrida de prueba, informe, comando, sala limpia, contexto, `ver_story` acotado, segunda ronda, tope
de stories por corrida, bloque `codigo`. Marca `modelo_real` registrada y salteada por defecto
(`--modelo-real`); esta spec no agrega casos con esa marca.

**Target Platform**: PC Windows del usuario (CMD/PowerShell), todo local.

**Project Type**: servicios locales (agentes A2A) + comandos de terminal.

**Performance Goals**: `equipo medir` en menos de 1 minuto sobre una cadena completa (SC-001); las
corridas con modelo real dependen del modelo y de la cuota (250 a 450 pedidos cada una).

**Constraints**: `validacion/` no usa red, modelo ni el tablero (FR-034). Ninguna instrucción, agenda
ni dato de prueba lleva términos del dominio de la Feature. Sin secretos en actas, métricas ni datos
de prueba. Cada cambio de código lleva su test, la debilidad que ataca y la métrica que la comprueba.
Las corridas con modelo real las hace el usuario; el plan gratuito no se supera.

**Scale/Scope**: 7 métricas, 19 debilidades, 6 roles, 5 agendas, hasta cuatro corridas de la cadena
(dos por versión).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.* Constitución **1.2.0**.

| Principio / sección | Cómo lo cumple el plan | Estado |
| --- | --- | --- |
| I. Agentes independientes, protocolos estándar (NO NEGOCIABLE) | No cambian agentes, protocolos ni el contrato MCP del tablero. El historial de `ver_story` se acota en el programa de agente genérico, no con un programa por rol ni tocando el tablero | ✅ |
| II. Permisos por rol, impuestos por el sistema (NO NEGOCIABLE) | Sin cambios de permisos ni de reglas del tablero. `medir` solo lee archivos | ✅ |
| III. Proceso fijo, decisiones libres | Se endurece el cómo (agendas e instrucciones, segunda ronda, paso "Actualizar fundamentos"); lo que se decide sigue siendo de los agentes. `segunda_ronda_desde` es un campo de la agenda, validado | ✅ |
| IV. Sala limpia (NO NEGOCIABLE) | Test automático de términos prohibidos sobre `roles/**`, `ceremonias/**` y `agente.yaml`, con la lista fuera de lo que leen los agentes. Los cambios de código no agregan conocimiento del dominio. Las actas de la corrida 1 (con texto del dominio) **no** entran al repositorio; los datos de prueba son neutrales o sintéticos y un test lo verifica (R9) | ✅ (ver nota) |
| V. Trazabilidad | Las métricas leen las actas; `cadena.json` guarda el commit del código; `docs/cambios-validacion.md` registra cada cambio con su debilidad y su métrica | ✅ |
| VI. Dos niveles de prueba (1.2.0) | (a) cada cambio de código con su test con el proveedor falso, suite completa en verde. (b) la corrección va primero a instrucciones, conocimiento y agendas; el código se toca solo con causa demostrada (R4: peso de `ver_story` medido y recorte inútil verificado; R6: umbral del motor), registrando debilidad y métrica; marca `modelo_real` aparte y salteada por defecto; un único proveedor y modelo por corrida, registrado en el acta | ✅ |
| VII. Simple y por etapas | Un paquete chico y un comando; dos variables de entorno; sin dependencias nuevas. Fuera de alcance: cambiar de modelo, LLM como juez, Jira, otras ceremonias | ✅ |
| VIII. Seguridad y costo | Plan gratuito, sin facturación. El contexto más grande y la segunda ronda suben los tokens por minuto: no se sube `COMPATIBLE_CONTEXTO` por defecto y se vigilan los 429 (R4, R13) | ✅ |
| Idioma y codificación | Código en español sin acentos ni eñe; informes en español y UTF-8 | ✅ |
| Flujo de trabajo | Rama propia; sin dependencias nuevas; las corridas con Gemini las hace el usuario | ✅ |

**Nota (IV)**: la entrada del plan proponía copiar las actas de las corridas del 6 de diciembre como
datos de prueba. Las de la corrida de prueba son neutrales (se comprobó que no tienen términos del
dominio ni la API key) y entran recortadas; las de la corrida 1 se reemplazan por actas sintéticas con
los mismos valores. Medir la corrida 1 real es `equipo medir` sobre `actas/`, que git ignora.

**Resultado del gate (pre-research)**: sin violaciones. **Re-check post-diseño**: sin cambios; el
diseño mantiene `validacion/` sin red ni modelo, el tablero intacto y los cambios de código acotados a
causas demostradas.

## Project Structure

### Documentation (this feature)

```text
specs/005-validacion-agentes/
├── plan.md              # este archivo
├── research.md          # decisiones R1 a R13 (con lo verificado y lo que cambia)
├── data-model.md        # métrica, informe, comparación, debilidad, campos nuevos
├── quickstart.md        # tests, medición, sala limpia, corridas de comprobación y cuota
├── contracts/
│   ├── comando-medir.md # equipo medir: argumentos, salida, códigos
│   ├── metricas.md      # metricas.json, metricas.md y comparacion.json
│   ├── agenda.md        # segunda_ronda_desde y bloque de contexto cerradas
│   └── contexto-turno.md # orden y marca del recorte; ver_story acotado
├── checklists/
│   └── requirements.md
└── tasks.md             # /speckit-tasks (no lo crea este comando)
```

### Source Code (repository root)

```text
validacion/                      # NUEVO: sin red, sin modelo, sin tablero
├── __init__.py
├── lector.py                    # lee cadena.json y el acta.json de cada eslabón
├── metricas.py                  # M1 a M7, una función por métrica
└── informe.py                   # metricas.json/.md, comparación con rangos, escritura atómica

equipo/__main__.py               # + subcomando 'medir'

ceremonia/
├── agenda.py                    # + segunda_ronda_desde; contexto 'cerradas'
├── contexto.py                  # recorte features → requerimientos → fundamentos; marca sin ruta; bloque cerradas
├── motor.py                     # + segunda ronda según segunda_ronda_desde; contexto cerradas;
│                                #   paso documento final reservado como el cierre; bloque
│                                #   fundamentos siempre en el turno de un paso documento
├── cadena.py, acta_cadena.py    # + bloque 'codigo' (commit del código) en cadena.json;
│                                #   copia fundamentos.md de cualquier eslabón que lo produjo (D8)
└── facilitador.py               # pasa el commit al iniciar la cadena

agente/
├── entorno.py                   # MAX_CARACTERES_CONTEXTO 24000; MAX_ENTRADAS_HISTORIAL
└── herramientas.py              # acota el historial del resultado de ver_story

ceremonias/
├── refinement.yaml              # segunda_ronda_desde: 1; contexto + cerradas; se_espera corregidos;
│                                #   paso "Actualizar fundamentos" (documento, TA) antes del cierre
├── story-writing.yaml           # se_espera corregidos; paso "Actualizar fundamentos" antes del cierre
├── cadena.yaml                  # Refinement: max_turnos 160
└── fundamentos|prioritization|planning.yaml   # se_espera corregidos (solo proceso)

roles/<rol>/instrucciones.md, conocimiento/     # reglas de oficio (solo proceso)

scripts/correr_experimento.py    # NUEVO: la corrida de comprobación (la corre el usuario)

docs/
├── debilidades-agentes.md       # clasificación, métrica, valor antes, meta y estado de D1 a D19
└── cambios-validacion.md        # NUEVO: archivo, debilidad, métrica, commit

tests/
├── conftest.py                  # + opción --modelo-real y marca modelo_real
├── test_validacion_lector.py, test_metricas.py, test_informe.py,
├── test_medir_comando.py, test_sala_limpia.py                  # NUEVOS
├── datos/terminos_prohibidos.txt, datos/actas/ (corrida de prueba recortada y actas sintéticas)
└── test_contexto.py, test_herramientas.py, test_motor.py, test_motor_cadena.py, test_cadena.py,
    test_agente_entorno.py, test_conocimiento.py, test_agenda.py   # ampliados o ajustados

pyproject.toml                   # + marca modelo_real
.env.example                     # MAX_CARACTERES_CONTEXTO 24000; MAX_ENTRADAS_HISTORIAL
```

**Structure Decision**: lo nuevo de medición va en un paquete propio (`validacion/`) con funciones
puras, como `ceremonia/contexto.py` en la 004; el comando es una capa fina en `equipo`. Los cambios
de código existente son aditivos y con valores por defecto, así las agendas y los tests de las specs
003 y 004 siguen valiendo (excepto el umbral de la segunda ronda, que se ajusta a propósito).

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
| --- | --- | --- |
| Cambios de código en el programa de agente (`ver_story` acotado) y en el motor (recorte, `cerradas`, segunda ronda), que la constitución 1.1.1 no permitía y la 1.2.0 sí | Causa demostrada en el sistema: un `ver_story` pesa de 5 000 a 7 400 tokens (77 % es historial) y desborda el contexto; el recorte actual manda a leer un archivo que los agentes no pueden abrir; el motor no abre la segunda ronda con diferencias de una posición | Solo instrucciones: no pueden cambiar cuánto texto recibe el modelo ni una regla del motor |
| Variable de entorno nueva `MAX_ENTRADAS_HISTORIAL` | Ajustar cuánto historial ve el modelo sin tocar código entre corridas | Constante fija: obligaría a editar código para cada ajuste de la comprobación |
| Paquete nuevo `validacion/` | Separa el análisis de actas del tiempo de ejecución del motor y no usa red ni modelo | Dentro de `ceremonia/`: mezclaría el medidor con el motor y sus reglas de importación |
