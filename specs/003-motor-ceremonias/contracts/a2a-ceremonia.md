# Contrato: mensajes A2A de una ceremonia

Amplía `specs/002-agente-a2a/contracts/a2a.md`. Sin la metadata nueva, nada cambia.

## 1. Facilitar (comando → SM)

Mensaje A2A al SM. Texto: `Facilitá la ceremonia <nombre>.` (el texto no se usa; lo exige A2A).

| Metadata | Tipo | Reglas |
|---|---|---|
| `facilitar` | str | Nombre de una ceremonia en `ceremonias/` |
| `stories` | int | Opcional, ≥ 1; solo achica `max_stories` |
| `remitente` | str | `usuario` (por defecto) |

**Respuesta (texto, inmediata)**:

```text
Ceremonia iniciada: <id>
Acta: actas/<id>/
```

**Errores** (`InvalidParams`, mensaje en español, sin iniciar nada):

| Caso | Mensaje |
|---|---|
| El agente no facilita | `Solo el Scrum Master facilita ceremonias.` |
| El rol no facilita esa ceremonia | `No facilito la ceremonia 'x'. Ceremonias que facilito: refinement.` |
| Agenda inexistente o inválida | Los mensajes de `contracts/agenda.md` |
| Ceremonia en curso | `Ya hay una ceremonia en curso: <id>. Esperá a que termine o detenela con: uv run python -m equipo ceremonia --detener` |
| Participantes caídos | `No están levantados: Dev Bruno (dev-bruno), Quality Engineer (qe). Levantá el equipo con: uv run python -m equipo levantar` |
| `stories` inválido | `'stories' tiene que ser un número entero, 1 o más.` |

Los participantes se verifican pidiendo su Agent Card (tiempo corto, en paralelo).

Nota: quién puede facilitar lo decide la configuración (`facilita` en `roles/<rol>/agente.yaml`).
El mensaje nombra al Scrum Master porque en este equipo es el único rol con `facilita`; si eso
cambia en una spec futura, hay que revisar el texto.

## 2. Detener (comando → SM)

Metadata `{"detener_ceremonia": true}`. Respuesta: `Ceremonia <id> detenida. Acta: actas/<id>/` o
`No hay ninguna ceremonia en curso.` Un agente que no facilita responde el error de la tabla
anterior.

## 3. Turno (SM → participante)

`enviar(url, texto, conversacion="<id>/<agente>", metadata={"ceremonia": "<id>", "remitente": "sm"},
tiempo=TIEMPO_MAXIMO_TURNO)`. El agente lo procesa como cualquier mensaje de la spec 002 (con sus
herramientas y consultas, que llevan la misma ceremonia).

**Texto del turno** (plantilla; las líneas entre corchetes solo si aplican):

```text
[Ceremonia: <nombre> (<id>)]
Paso: <nombre del paso> (<n> de <total>)
[Story en curso: <US-n> — <título>]
Qué se espera: <se_espera del paso>
[Responsable del paso: <nombre>]

Lo dicho en este paso desde tu último turno:
- <Nombre>: <texto>
- <Nombre>: (pasó)
- <Nombre>: (no respondió)
[(Todavía no habló nadie en este paso.)]

Respondé lo que decidas como <tu rol>. Podés usar tus herramientas del tablero y consultar a otros.
Si no tenés nada que agregar, respondé exactamente: Paso.
```

**Ronda independiente** (también la re-estimación): la metadata lleva además
`"sin_consultas": true`. El agente, en ese mensaje, no le ofrece al modelo las herramientas
`consultar_*` (y si el modelo igual pide una, no se ejecuta: "La herramienta consultar_<id> no está
disponible para vos."), así nadie puede preguntarle a otro su estimación. El texto del turno no
menciona consultar a otros. Sin la marca, o con `false`, el agente ofrece todas sus herramientas;
la marca vale solo para ese mensaje. Un valor que no es booleano es un error `InvalidParams`
(`'sin_consultas' tiene que ser true o false.`). Research R17.

**Variantes**:

- **Ronda independiente con estimación**: sin la sección "Lo dicho…"; la última línea es
  `Respondé con una línea "Estimación: <n>" (1, 2, 3, 5, 8, 13 o 21) y una justificación breve. No
  registres la estimación en el tablero.` En la re-estimación se agregan las estimaciones de la
  ronda anterior y la discusión.
- **Registro de la estimación** (turno `registro`): `El equipo acordó <n> story points para
  <US-n>. Registralos en el tablero con estimar_story.` [+ `Quedó anotada la diferencia: <detalle>.`]
- **Cierre** (al SM): incluye, armado por el motor desde el tablero, el resultado por story
  (estado, story points, criterios faltantes), las stories no tratadas y cómo terminó la corrida;
  pide: `Resumí en dos secciones, "Decisiones" y "Pendiente", lo que pasó en la ceremonia. No
  cambies el tablero.`

**Respuesta esperada**: texto libre; `Paso.` para pasar (research R6); en estimación, una línea
`Estimación: <n>` (research R8). Errores A2A → `falla`; sin respuesta a tiempo o agente caído →
`sin_respuesta` (research R6).
