# Pre-registro de la medición de la spec 015

Se escribe y se commitea **antes** de la corrida real. Fija qué se mide y cómo se lee, para que no
cambie después de ver el resultado. Spec: [specs/015-retrospectiva-evidencia-precisa/spec.md](../specs/015-retrospectiva-evidencia-precisa/spec.md).

## Lo que se congela

| Qué | Cómo se comprueba |
|---|---|
| Los términos de M9 | `validacion/debilidades.yaml`, SHA-256 `f0cfcee4b20a58f5d12f3dd03df930ddb17b187d931f1c87b8190f5a15ebd794`; sin cambios desde el commit `539f613` (spec 010) |
| La lógica de M9.a y M9.b | la sección «M9» de `validacion/metricas.py` (de «# --- M9» a «# --- todas juntas», con saltos de línea `\n`), SHA-256 `3c73ab6bfe635a1e4263149aedfb701badfeb5d8abf12b680f567234da8e52bc`; idéntico al del commit `e195168`, anterior a esta spec |
| El código que se prueba | commit `407fad5` (detalle de señales, evidencia principal y regla «evidencia no coincide») |

Desde este commit ninguno de esos tres puntos se toca. Si algo de M9 tuviera que cambiar, se anota
aparte y la corrida se informa con la versión congelada.

## Qué se mide en la corrida real

Una cadena de 3 stories con la Feature y los requerimientos de siempre, un único proveedor y
modelo (los que quedan en el acta), aprobación humana en la compuerta.

1. **M9.a y M9.b**, con dos lecturas que se publican **las dos**:
   - *automática*: el valor que calcula `equipo medir`;
   - *manual*: la persona lee cada propuesta contra el acta que cita y dice si la coincidencia con
     la debilidad conocida se confirma (en la spec 010 así se descartó el M9.a = 1 del 27/12: el
     cálculo relacionó P1 con D7 por «preguntas abiertas», «cierre» y «dueño», pero P1 se apoyaba
     en una falsa alarma de M7).
2. **Cantidad de propuestas** del acta de la retrospectiva.
3. **Cuántas quedaron «evidencia no coincide»**, y con qué motivo.
4. **SC-004 de la spec 010**: el equipo propone al menos una acción sostenida con evidencia de
   actas que coincide con una debilidad conocida, **confirmada a mano**. Las coincidencias solo con
   métricas u observaciones no lo cumplen.
5. Que `contexto_recortado` de la retrospectiva siga vacío (M5 = 0) y la cuota usada.

## Reglas de lectura (fijadas ahora)

- Una propuesta «evidencia no coincide» no cuenta para M9 (como las no válidas), pero se informa
  con su cantidad y su motivo.
- El resultado se publica tal cual, **sea cual sea**. Si M9.a y M9.b siguen en 0, se dice, y se
  dice qué sí mejoró (cantidad de propuestas, propuestas bien atribuidas, propuestas frenadas).
- Una sola corrida no prueba que el resultado se repita: depende del modelo.
- La lectura manual es de la persona; Claude puede preparar el cotejo pero no decide la
  coincidencia.

## Ajuste antes de la corrida (commit `ed45718`)

Después del pre-registro y antes de gastar cuota, se ajustó el detalle de señales: cada métrica
informa en su detalle dónde está (eslabón, story, turno y agente, o registro) y los valores van a
dos decimales. Es una ampliación del detalle que ve el equipo y no toca M9: la sección «M9» de
`validacion/metricas.py` y `validacion/debilidades.yaml` conservan los mismos SHA-256 de arriba, y
el código que se prueba en la corrida es el de `ed45718`.
