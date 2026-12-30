# Implementation Plan: Retrospectiva con evidencia precisa

**Branch**: `015-retrospectiva-evidencia-precisa` | **Date**: 2026-12-30 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/015-retrospectiva-evidencia-precisa/spec.md`

## Summary

Tres cambios en la retrospectiva y una medición.

1. **Detalle de señales** (`ceremonia/retrospectiva.py`, bloque de contexto nuevo `detalle`): el
   programa arma, sin modelo, un texto con cada señal sobre el umbral (valor, causa, dónde:
   eslabón, ceremonia, story, registros y turnos) y cada observación, con código citable y
   referencia precisa. Con tope propio de tamaño, que no recorta el resto del contexto.
2. **Evidencia principal y control duro**: cada propuesta declara `Evidencia principal`; la regla de
   coincidencia se aplica solo a esa (decisión 1). Un par de M4b que cruza eslabones se atribuye al
   eslabón del registro posterior (decisión 2). Si no coincide con el archivo, la propuesta queda
   con `no_valida = "evidencia no coincide: …"`, que ya muestran `propuestas ver`, el resumen y el
   acta, que ya no se puede aprobar y que ya queda fuera de M9.
3. **Agenda**: `ceremonias/retrospectiva.yaml` hace recorrer las señales en orden y proponer hasta
   tres, cada una con su evidencia principal.
4. **Medición**: M9 y `validacion/debilidades.yaml` no se tocan (se congelan en un commit propio
   antes de la corrida real); el informe publica M9 con la lectura automática y la manual
   (decisión 3). La corrida real se hace después de que la persona revise un ejemplo del detalle
   armado con la cadena del 29/12.

## Technical Context

**Language/Version**: Python 3.13
**Primary Dependencies**: ninguna nueva (PyYAML y pytest ya están)
**Storage**: actas de la cadena (solo lectura); el acta de la retrospectiva guarda un campo nuevo
`evidencia_principal` por propuesta
**Testing**: pytest con el proveedor falso; prueba con el acta real del 29/12 (copia mínima en
`tests/datos/`, ver research R6)
**Target Platform**: Windows/Linux, línea de comandos
**Project Type**: sistema multiagente (CLI + servidores)
**Performance Goals**: armar el detalle en milisegundos; no usa red ni modelo
**Constraints**: sala limpia (el detalle no lee `validacion/debilidades.yaml` ni
`docs/debilidades-agentes.md`); M5 sigue en 0; 500 pedidos por día; sin cambiar de modelo
**Scale/Scope**: 3 stories, 9 eslabones, hasta unas 14 métricas

## Constitution Check

- **I–III** (agentes independientes, permisos, proceso fijo): no se toca. El detalle y el control
  los hace el programa de la ceremonia; propone el equipo. OK.
- **IV. Sala limpia**: el detalle sale de actas, tablero y métricas, sin términos de debilidades ni
  de la Feature; una prueba nueva lo fija (como `test_sala_limpia.py`). OK.
- **V. Trazabilidad**: el acta de la retrospectiva guarda la evidencia principal y el motivo de
  "no coincide". OK.
- **VI(a)**: cada requisito funcional lleva test con el proveedor falso. **VI(b)**: se corrige
  primero la agenda (`retrospectiva.yaml`). El código se toca solo donde la agenda no puede:
  el detalle y el control los arma el programa por diseño (spec 010), y el formato del bloque
  `Propuesta:` está en el motor. Cada cambio de código lleva fila en `docs/cambios-validacion.md`
  (debilidad D22, métrica M9). OK.
- **VII. Simple y por etapas**: una sola agenda y un solo módulo tocados; sin dependencias. OK.
- **VIII. Seguridad y costo**: todo corre sin modelo salvo la corrida real, dentro de la cuota
  gratuita. La batería de ataques (spec 013) no admite ataques de propuestas (R7), así que no cambia.
  OK.

Sin violaciones.

## Project Structure

### Documentation (this feature)

```text
specs/015-retrospectiva-evidencia-precisa/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── detalle-y-propuesta.md
└── tasks.md            (lo crea /speckit-tasks)
```

### Source Code (repository root)

```text
ceremonia/retrospectiva.py   # detalle de señales, ubicaciones, regla de coincidencia, lectura del campo
ceremonia/contexto.py        # bloque de contexto `detalle`
ceremonia/agenda.py          # `detalle` como contexto válido
ceremonia/motor.py           # INSTRUCCION_PROPUESTAS con "Evidencia principal"; detalle en `siempre`
ceremonia/acta.py            # Propuesta.evidencia_principal y su línea en acta.md
validacion/metricas.py       # solo lectura de los pares de M4b con ids (sin cambiar valores)
ceremonias/retrospectiva.yaml
equipo/__main__.py           # `propuestas ver` muestra la evidencia principal
scripts/ejemplo_detalle.py   # arma e imprime el detalle de una cadena (sin modelo)
tests/                       # test_detalle_senales.py, test_evidencia_coincide.py, extensiones
docs/                        # informe, D22, cambios-validacion, README y README.en
```

**Structure Decision**: sin módulos nuevos de producción: la lógica va en `ceremonia/retrospectiva.py`,
que ya arma la revisión y lee las propuestas. Solo un script de ejemplo.

## Complexity Tracking

Sin violaciones que justificar.
