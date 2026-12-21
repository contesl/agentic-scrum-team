# Implementation Plan: Calidad del trabajo del equipo

**Branch**: `006-calidad-equipo` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Input**: `specs/006-calidad-equipo/spec.md`

## Summary

Tres cambios de especificación (agendas e instrucciones) y tres métricas nuevas. **No se toca el motor** (`ceremonia/`, `agente/`, `tablero/`): el motor ya soporta todo lo que se necesita. El único código es de medición (`validacion/`).

- DoR: el paso único se separa en revisión cruzada, turno del criterio 9 y registro con reparto fijo.
- D20: un paso nuevo al inicio del Backlog Refinement y de la Sprint Planning, y la Planning pasa a actualizar los fundamentos.
- Medición: M3b, M4b y M8, calculables sobre las tres corridas hechas.

Las decisiones y su evidencia están en [research.md](research.md).

> **`logs/` no se borra ni se limpia** hasta haber recalculado M3b sobre las tres corridas (etapa 2). Conviene además copiarlo fuera del repositorio. Las actas no guardan las consultas `ver_story`.

## Decisiones del usuario (08/12/2026)

1. **M4b**: detecta 3 de 4 duplicados; R-8 se escapa ("detecta paráfrasis cercanas, no todas"). Cero falsos positivos solo en actas inventadas. En corridas reales se informa como "pares candidatos", cota superior que se lee a mano, sin meta dura.
2. **M3b**: (a) no baja de 21 de 30; (b) y (c) mejoran respecto de 2a y 2b.
3. **M8**: la corrida 2b se informa "no aplica", no cero.
4. **Corridas**: ver "Cómo se corre".

## Cómo se corre

- Una sola cadena por día, **después de las 05:00** (renovación del cupo), y nada más con el modelo ese día.
- Si se corta, se sigue al día siguiente, también después de las 05:00, con `uv run python scripts/correr_experimento.py --continuar`. No se repite desde cero ni se activa facturación.

## Technical Context

**Language/Version**: Python 3.13

**Primary Dependencies**: las actuales; ninguna nueva

**Storage**: archivos (`actas/`, `logs/`, `ceremonias/*.yaml`, `roles/`)

**Testing**: `uv run pytest -m "not lento"` por etapa; `uv run pytest` completo una vez al final; `uv run ruff check`

**Target Platform**: Windows, PC del usuario

**Project Type**: CLI y agentes locales

**Performance Goals**: no aplica

**Constraints**: 500 pedidos por día en el plan gratuito; medición sin red ni modelo

**Scale/Scope**: 3 agendas con cambios de pasos, 4 roles, 3 métricas, 2 documentos de seguimiento

## Constitution Check

| Principio | Verificación | Resultado |
|---|---|---|
| I y II. Agentes, protocolos, permisos | Sin herramientas ni permisos nuevos | Cumple |
| III. Proceso fijo | Los pasos nuevos son datos de la agenda | Cumple |
| IV. Sala limpia | Textos solo de proceso; el extracto de test se reescribe con sustantivos genéricos y no lo lee ningún agente | Cumple |
| V. Trazabilidad | Las actas no cambian de formato | Cumple |
| VI(a). Tests | Cada FR de software tiene test con datos inventados o guiones | Cumple |
| VI(b). Especificación primero | Solo agendas e instrucciones; el código nuevo es instrumentación; cada cambio con su fila en `docs/cambios-validacion.md` | Cumple |
| VII. Simple | No se crea el bloqueo de herramientas por paso ni un bloque de contexto nuevo | Cumple |
| VIII. Costo | Plan gratuito; las corridas las hace el usuario | Cumple |

Revisión posterior al diseño: sin cambios. No hay violaciones que justificar.

## 1. DoR verificado y hablado

### Evidencia

En los 9 pasos de DoR de las tres corridas (3 por corrida):

- Dev Ana registró los criterios 1, 2, 3, 4, 6 y 9 en un solo turno, las 9 veces. En la corrida 1 además respondió "Paso": registró sin decir nada.
- Dev Bruno respondió "Paso" las 9 veces: al llegar su turno no le quedaba nada.
- El paso tiene una sola vuelta y mezcla hablar y registrar. La indicación "hablá antes de registrar" no tiene un turno en el que cumplirse.

### Pasos nuevos (reemplazan "Definition of Ready", dentro del bloque por story)

| Paso | Tipo | Responsable, participantes | Qué se espera |
|---|---|---|---|
| Revisión del DoR | discusion, 1 vuelta | sm; `[dev-ana, dev-bruno]` | Dev Ana consulta `ver_story` y dice "criterio 4" y "criterio 6"; Dev Bruno responde. No se registra |
| Criterio 9 y criterios del PO (DoR) | discusion, 1 vuelta | po; `[po, dev-ana]` | El PO explica los criterios 1, 2, 3 y 9 (qué quiere ver en la Review); Dev Ana responde. No se registra |
| Registro del DoR | discusion, 1 vuelta | sm; `[qe, ta, dev-ana, dev-bruno, sm]` | Reparto fijo: QE 5 y 8; TA 7; Dev Ana 1, 2, 3 y 9; Dev Bruno 4 y 6; SM 10. Antes de registrar, `ver_story`. "No cumplido" es válido y el motivo dice qué falta |

**Reparto cambiado al implementar (decisión del usuario, 08/12/2026)**: el motor muestra a cada agente solo lo dicho en el paso en curso. Con el reparto anterior, quien registraba los criterios 1, 2, 3 y 9 no escuchaba la conversación. Ahora cada Dev registra lo que se habló en un paso donde habló después del otro.

### Por qué esto sí puede cambiar el comportamiento

- **Reparto fijo**: ningún Dev puede, siguiendo la agenda, registrar los seis.
- **Escucha antes de registrar**: Dev Bruno oye a Dev Ana sobre el 4 y el 6; Dev Ana oye al PO sobre el 1, 2, 3 y 9, en un turno donde registrar no es lo pedido.
- **Criterio 9**: el PO entra al DoR.

No está garantizado: el motor no impide llamar `registrar_dor` en la revisión. Eso se ve en M3b y en los logs. No se agrega bloqueo en esta spec, porque no hay causa demostrada en el sistema: hoy el agente nunca tuvo un turno separado. Si en la corrida nueva igual registra en bloque o en la revisión, queda como límite del modelo y la decisión de un bloqueo pasa a otra spec (FR-012).

### Turnos y consumo

| Turnos nuevos por cadena | |
|---|---|
| Backlog Refinement, DoR (+4 por story, 3 stories) | +12 |
| Backlog Refinement, preguntas y registro de respuestas | +4 |
| Sprint Planning, preguntas y registro de respuestas | +4 |
| **Total** | **+20** (unos 30 a 50 pedidos) |

### Compensación (solo agendas)

**Criterio** (decisión del usuario): no se saca de ningún paso a Dev Ana, Dev Bruno ni el PO. Sus "Paso" en las tres corridas son pasividad del modelo, no falta de utilidad del rol, y esta spec busca que el equipo converse. Solo sale el SM de los pasos donde facilita y no aporta contenido.

| Cambio | Evidencia en las corridas 1, 2a y 2b | Turnos por cadena |
|---|---|---|
| Aclaración: sale `sm` | 0 de 18 turnos con contenido | -6 |
| Dependencias, riesgos y action items: sale `sm` | 0 de 9 | -3 |
| Ajuste de candidatas: sale `sm` | 0 de 3 | -1 |
| Fundamentos, Aportes: `max_vueltas` de 2 a 1 | la vuelta 2 fue toda "Paso" en las dos corridas en que corrió | -3 |
| **Total** | | **-13** |

No se toca `max_vueltas` de la Aclaración: ahí el PO incorpora lo que proponen el QE y el TA.

### Peor caso

**Turnos por story** (tope del paso `por_story`: `max_turnos: 40`):

| Paso | Turnos como máximo |
|---|---|
| Aclaración (5 participantes, 2 vueltas) | 10 |
| Estimación con segunda ronda y registro | 13 |
| Dependencias, riesgos y action items (5 participantes) | 5 |
| DoR (revisión 2, criterio 9 2, registro 5) | 9 |
| Ready | 1 |
| **Total** | **38 de 40** |

**Turnos del Refinement en la cadena**: fuera de las stories son 16 (presentación 1, ajuste 10, preguntas 3, registrar respuestas 1, cierre 1) más 1 de "Actualizar fundamentos".

- Con 3 stories, como en las tres corridas: 3 x 38 + 16 + 1 = 131.
- Con 4 stories: 4 x 38 + 16 + 1 = **169, por encima del tope actual de 160**. Los dos eslabones de Refinement de `ceremonias/cadena.yaml` pasan a `max_turnos: 170`. Es un tope: no consume cupo si no se usa.

**Pedidos por cadena**: hoy 250 a 450. Turnos nuevos: +30 a +50 pedidos. Compensación: -13. Resultado: **267 a 487 de 500**, estimado con 3 stories.

Medido después: 250 en la cadena del 09/12; 212 a 255 en las cuatro cadenas con 3 stories.

El peor caso **queda por encima de 480** y se deja así: no se recorta más. Si el cupo se agota, se sigue al día siguiente con `--continuar`: los eslabones terminados no se repiten y solo se corre de nuevo, completo, el eslabón cortado. Si el cortado es un Refinement, ese día se vuelve a gastar lo de todo el eslabón. Con 4 stories el consumo sería mayor que esta estimación.

## 2. D20: preguntas con dueño

**Agenda, sin código.** El documento de fundamentos ya llega a cada agente en su primer turno, pero nunca hubo un turno que pidiera responder.

El motor muestra a cada agente solo lo dicho en el paso en curso. Por eso quien escribe el documento tiene que estar en el paso donde se responde, y escribir enseguida.

Al inicio del Backlog Refinement y de la Sprint Planning, dos pasos:

1. **"Preguntas con dueño"**: discusion, responsable `sm`, participantes `[sm, po, ta]`, 1 vuelta. El SM copia las preguntas con dueño; el dueño (PO o TA) responde cada una con "decido: ..." o "se decide en la ceremonia X porque falta Y".
2. **"Registrar respuestas"**: documento, responsable `ta`, `fundamentos.md`. La decidida pasa a "Decisiones" citando su número; la pospuesta queda abierta con razón y plazo. Si no hubo respuestas, el TA contesta "Paso" y el documento no cambia.

Además:

- **Numeración**: Fundamentos escribe cada pregunta como `- P1: ¿...? (Dueño: PO)`; las reescrituras conservan el número.
- El "Actualizar fundamentos" del final del Refinement y de Story Writing sigue, con la misma regla. La Planning no necesita uno al final.

**Qué cuenta como decisión registrada** (determinístico): la pregunta ya no está en "Preguntas abiertas y riesgos" del documento final **y** "Decisiones" la cita por su número o repite al menos la mitad de sus palabras. Lo dicho solo en el chat no cuenta. Un cambio en el tablero tampoco alcanza solo: no se puede saber sin un modelo a qué pregunta responde, así que la decisión tiene que figurar además en el documento.

Si el nuevo agente no trae las preguntas o el TA no actualiza el documento, M8 lo muestra y no se corrige más en esta spec.

## 3 y 4. Métricas

Contrato completo en [contracts/metricas.md](contracts/metricas.md); entidades en [data-model.md](data-model.md).

| Métrica | De dónde sale |
|---|---|
| M3b.a verificado | `logs/<agente>.log` (orden de `ver_story` y `registrar_dor`) y las actas (turnos) |
| M3b.b hablado, M3b.c criterio 9 | actas: turnos de los pasos de DoR |
| "No cumplido" | actas: resultado por story (informativa, en el detalle) |
| M4b | actas: `crear_registro` aceptados |
| M8 | `fundamentos.md` de la cadena y de cada eslabón |

- **M3 y M4 no cambian**: mismos nombres, cálculo y umbral. Las nuevas se agregan al final del mismo informe y de la comparación; M3 y M4 se leen como "solo para comparar con la 005".
- **M4b es "pares candidatos"**: cota superior que se lee a mano. Calibración con el extracto versionado (`tests/datos/registros_corrida_1.json`), umbral 0,5: el test exige R-5, R-6 y R-7, y cero pares en actas inventadas sin duplicados. Al reescribir los sustantivos se usa el mismo reemplazo en todas las apariciones.
- **Comprobación en la PC**: `equipo medir` sobre la corrida 1 original da los mismos pares que el test. En las corridas reales el usuario lee los pares y el informe dice cuántos son duplicados.
- **Recálculo de las tres corridas**: `uv run python -m equipo medir <id>` por cada una. No usa modelo ni red y no modifica actas ni logs. Si en los logs no coinciden los turnos de un agente con los del acta, M3b.a sale "sin medir".

Valores preliminares (prototipo, se confirman en la etapa 2): M3b.a cerca de 8, 21 y 21 de 30; M3b.b y M3b.c en 0; M8 en 2, 3 y "no aplica".

## 5. Etapas

El detalle, el orden y los puntos de commit están en [tasks.md](tasks.md). En resumen: métricas y valor antes; agendas e instrucciones; registro; cierre de código con los tests lentos una sola vez; validación del usuario.

## 6. Registro de debilidades

Cambios en `docs/debilidades-agentes.md`:

| # | Dónde | Métrica | Tipo de meta | Meta | Valor antes | Estado inicial |
|---|---|---|---|---|---|---|
| D5 | agenda | M3b | relativa | (a) no baja de 21 de 30; (b) mayor que 2a y 2b | el de las métricas | abierta |
| D10 | agenda | M3b | relativa | (b) y (c) mayores que 2a y 2b | el de las métricas | abierta |
| D19 | instrucciones | M4b | revisión | lectura a mano de los pares candidatos; sin meta numérica | el de las métricas | abierta |
| D20 (nueva) | agenda | M8 | relativa | menor que 2a | 2a: 3; 2b: no aplica (corrida 1: 2) | abierta |

El estado "sin cambio, límite del modelo" de la 005 queda en las notas, con sus valores de M3 y M4. D19 no recibe cambios de instrucciones nuevos: solo se mide mejor.

Tests: `tests/test_debilidades_doc.py` acepta D1 a D20 y las métricas `M3b`, `M4b` y `M8`; `tests/test_cambios_validacion.py` tiene el mismo rango y lista de métricas, y también se actualiza. Las filas nuevas de `docs/cambios-validacion.md` van en la tabla existente (el test lee una sola tabla).

## 7. Riesgos

| Riesgo | Qué se hace |
|---|---|
| El agente registra igual en la revisión o en bloque | Estado "sin cambio, límite del modelo"; el bloqueo por paso se propone para otra spec |
| La revisión se llena de "Paso" | M3b.b lo muestra; no se reintenta en esta spec |
| El PO responde pero el TA no lo pasa al documento | M8 no baja; la lectura de actas lo distingue |
| Se supera la cuota o se corta la cadena | Se sigue al día siguiente con `--continuar`; mientras esté incompleta no fija estados |
| Falla del servicio en Fundamentos (como en 2b) | M8 sale "no aplica" en esa corrida |
| `logs/` borrado antes de recalcular | M3b.a de las corridas viejas queda "sin medir"; copiar `logs/` al empezar |
| M4b marca falsos positivos | Esperado: son candidatos; la lectura humana manda |
| La compensación baja M1 o M2 | Se compara en la validación; si bajan, estado "empeoró" y el usuario decide si se revierte |
| Los turnos nuevos rompen guiones de tests | Se ajustan junto con las agendas |
| M1, M2, M5 o M6 empeoran (más turnos, más contexto) | Estado "empeoró" y decisión del usuario sobre revertir |

**Si la corrida real no mejora**: se registra el estado final y no se vuelve a tocar nada en esta spec.

## Project Structure

```text
specs/006-calidad-equipo/
├── plan.md, research.md, data-model.md, quickstart.md
├── contracts/metricas.md
└── tasks.md            # lo crea /speckit-tasks

ceremonias/             # refinement, planning, fundamentos, story-writing, cadena (comentario)
roles/                  # dev, sm, po, ta: instrucciones.md
validacion/             # lector.py (logs y documentos), metricas.py
docs/                   # debilidades-agentes.md, cambios-validacion.md, informe-validacion.md
tests/                  # métricas, datos/registros_corrida_1.json, guiones
```

**Structure Decision**: se usa la estructura existente; no hay módulos nuevos.
