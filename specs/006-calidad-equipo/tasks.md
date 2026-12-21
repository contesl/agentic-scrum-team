---
description: "Lista de tareas de la spec 006: calidad del trabajo del equipo"
---

# Tasks: Calidad del trabajo del equipo

**Input**: `specs/006-calidad-equipo/` (spec.md, plan.md, research.md, data-model.md, contracts/metricas.md, quickstart.md)

**Tests**: SÍ (constitución VI a). En cada etapa de código, el test se escribe primero y tiene que fallar.

**Orden**: métricas (US1), agendas e instrucciones (US2, US3), registro (US4), cierre de código y validación (US5, US6).

## Formato: `[ID] [P?] [Story?] [Esfuerzo] [USUARIO?] Descripción`

- **[Low]** / **[Medium]**: esfuerzo. Medium es para lo que redacta instrucciones o agendas, o toca el motor de medición.
- **[USUARIO]**: solo lo hace el usuario.
- **[P]**: se puede hacer en paralelo.

## Convenciones para todas las tareas

- Español; código sin acentos ni eñe; `encoding="utf-8"`; sin dependencias nuevas.
- No se toca `ceremonia/`, `agente/` ni `tablero/`.
- `validacion/` no usa red, modelo ni tablero.
- Ningún test lee `.env`, `actas/`, `logs/`, `datos/` ni `experimento/` del repo: usa datos inventados o `tests/datos/`.
- Sala limpia: agendas, instrucciones, conocimiento y datos de test sin términos del dominio de la Feature.
- Cada cambio lleva su fila en la tabla existente de `docs/cambios-validacion.md` (Archivo, Debilidad, Métrica, Commit "pendiente"). La instrumentación va con debilidad "ninguna" y métrica "revisión".
- Cada etapa de código termina con `uv run pytest -m "not lento"` en verde, como comando suelto. **Los tests lentos se corren una sola vez, en la etapa 8.**
- **No borrar ni limpiar `logs/`** hasta terminar la etapa 4.
- **Las etapas 5, 6 y 7 quedan abiertas hasta T031**: la constitución no da una tarea por terminada sin `uv run pytest` completo en verde. Sus puntos de commit son intermedios.

---

## Etapa 0: Preparación

- [X] T001 [Low] [USUARIO] Copiar la carpeta `logs/` a una carpeta fuera del repositorio (solo bloquea T013)

---

## Etapa 1: M4b, duplicados reales (US1)

**Prueba independiente**: el extracto da R-5, R-6 y R-7 como pares candidatos; las actas inventadas sin duplicados dan 0.

- [X] T002 [US1] [Medium] Crear `tests/datos/registros_corrida_1.json` con R-1 a R-8 (id, ceremonia, story, tipo, descripción) tomados de `actas/2026-12-06_11-51-51_cadena/` (`cambios_tablero` con `crear_registro` aceptado). Reemplazar cada sustantivo del dominio por uno genérico, el mismo en todas sus apariciones, sin que dos palabras distintas compartan las primeras 5 letras ni que dos iguales dejen de compartirlas. No copiar nada más del acta. Sumar el archivo a `ARCHIVOS` en `tests/test_datos_de_prueba.py` y revisar a mano que no quede ningún sustantivo del dominio que la lista de términos no cubra
- [X] T003 [US1] [Low] Escribir los tests de M4b en `tests/test_metricas_procesos.py`: con el extracto, R-5, R-6 y R-7 aparecen en algún par con R-1 a R-4 y R-8 no; con actas inventadas sin duplicados da 0; dos registros casi iguales de stories distintas en la misma ceremonia no cuentan; M4 no cambia. En `tests/test_informe.py`: una meta de tipo `informativa` se muestra "sin meta" y la comparación concluye "se lee a mano"
- [X] T004 [US1] [Medium] Implementar `m4b` en `validacion/metricas.py` según `contracts/metricas.md`: contención (palabras comunes sobre las del registro más corto) ≥ 0,5; entre ceremonias, o de la misma story; palabras de 3 letras o más, sin acentos, raíz de 5 letras; palabras vacías: de del la las el los en con para por que una uno un y o a al se su sus como riesgo tecnico validar asegurar correctamente. El detalle lista cada par con sus ids (R-n) y su similitud. Nombre: "Pares candidatos a duplicado"; `aproximacion=True`; la definición dice que es una cota superior que se lee a mano y que "detecta paráfrasis cercanas, no todas". Meta de tipo `informativa` (en `validacion/informe.py`: "sin meta" y conclusión "se lee a mano")
- [X] T005 [US1] [Low] Agregar `m4b` a `METRICAS` en `validacion/metricas.py` (después de M7); actualizar `IDS` y `len(...) == 7` en `tests/test_informe.py` y `len(...) == 7` en `tests/test_medir_comando.py` (pasan a 8); filas de instrumentación en `docs/cambios-validacion.md`; correr `uv run pytest -m "not lento"`

**Punto de commit**: `Agregar M4b, pares candidatos a registros duplicados`

---

## Etapa 2: M3b, DoR verificado y hablado (US1)

**Prueba independiente**: con logs y actas inventados, cada parte cuenta solo lo que dice el contrato.

- [X] T006 [US1] [Low] Escribir los tests en `tests/test_validacion_lector.py` y en un archivo nuevo `tests/test_metricas_dor.py` (usando `tests/actas_sinteticas.py` y logs inventados en `tmp_path`): turnos de log y acta que coinciden; cantidades que no coinciden o sin `logs/` dan "sin medir", nunca 0; `ver_story` de otra story no verifica; vale el turno actual (antes del registro) o el anterior del mismo agente; vale el primer `registrar_dor` aceptado; un "Paso" de otro no cuenta como hablado; solo cuentan pasos cuyo nombre contiene "DoR" o "Definition of Ready"
- [X] T007 [US1] [Medium] En `validacion/lector.py`, leer `logs/<agente>.log` (formato de `contracts/metricas.md`): por ceremonia y conversación `<ceremonia>/<agente>`, cada `recibido` abre un turno con sus `herramienta` y `resultado` en orden; unir el turno n del log con el turno n del agente en el acta (data-model.md)
- [X] T008 [US1] [Medium] Implementar `M3b.a`, `M3b.b` y `M3b.c` en `validacion/metricas.py` según `contracts/metricas.md` (criterios de equipo 1, 2, 3, 4, 6 y 9; palabras de proceso por criterio; cantidad de "no cumplido" en el detalle de M3b.b; b y c con `aproximacion=True`; mayor es mejor). M3 no cambia
- [X] T009 [US1] [Low] Agregarlas a `METRICAS` antes de `m4b`; actualizar los ids y las cantidades en `tests/test_informe.py` y `tests/test_medir_comando.py` (pasan a 11); `docs/cambios-validacion.md`; correr `uv run pytest -m "not lento"`

**Punto de commit**: `Agregar M3b para medir si el DoR se verifica y se habla`

---

## Etapa 3: M8, preguntas sin decidir (US1)

**Prueba independiente**: con documentos inventados se distinguen decidida, pospuesta, sin decidir y "no aplica".

- [X] T010 [US1] [Low] Escribir los tests en `tests/test_metricas_procesos.py`: reconoce `(Dueño: PO)` y "al PO"; decidida solo si salió de "Preguntas abiertas y riesgos" y "Decisiones" cita su `P<n>` o repite al menos la mitad de sus palabras; "se decide en ... porque falta ..." es pospuesta y cuenta; una pregunta de una versión anterior que desaparece sin decisión cuenta; un turno fallido o sin respuesta en la ceremonia de Fundamentos da "no aplica"
- [X] T011 [US1] [Medium] En `validacion/lector.py`, cargar además los `fundamentos.md` de cada eslabón; en `validacion/metricas.py` implementar `m8` según `contracts/metricas.md` y data-model.md (`no_aplica`: "el documento de fundamentos puede haber perdido preguntas por fallas del servicio"; detalle con cada pregunta y su situación; `aproximacion=True`; menor es mejor). M7 no cambia
- [X] T012 [US1] [Low] Agregar `m8` al final de `METRICAS`; actualizar los ids y las cantidades en `tests/test_informe.py` y `tests/test_medir_comando.py` (pasan a 12); `docs/cambios-validacion.md`; correr `uv run pytest -m "not lento"`

**Punto de commit**: `Agregar M8 para contar preguntas con dueño sin decidir`

---

## Etapa 4: Valor antes y calibración (US1)

**T013 bloquea las etapas 5 y 6**: el valor antes se fija antes de tocar agendas o instrucciones. T014 a T016 no las bloquean (D19 no cambia instrucciones); hacen falta antes de T029 y del informe.

- [X] T013 [US1] [Low] Correr `uv run python -m equipo medir <id>` para `2026-12-06_11-51-51_cadena`, `2026-12-07_13-39-09_cadena` y `2026-12-08_11-21-34_cadena`. Verificar que M1 a M7 coinciden con `docs/informe-validacion.md` y anotar los valores nuevos en una sección "Valor antes" de `specs/006-calidad-equipo/research.md`. Esperado: M3b.a cerca de 8, 21 y 21 de 30; M3b.b y M3b.c en 0; M8 en 2, 3 y "no aplica". Si M3b.a de 2a o 2b no es 21 de 30, o b o c no dan 0, frenar y consultar (las metas de SC-003 dependen de eso)
- [X] T014 [US1] [Low] [USUARIO] Comprobar el umbral de M4b contra el texto original: en `actas/2026-12-06_11-51-51_cadena/metricas.md` tienen que figurar R-5, R-6 y R-7, y los mismos pares que da el extracto
- [X] T015 [US1] [Low] [USUARIO] Leer los pares candidatos de M4b en `actas/2026-12-08_11-21-34_cadena/metricas.md` y contar cuántos son duplicados reales (informativo, sin meta)
- [X] T016 [US1] [Medium] Anotar el resultado de T014 y T015 en `specs/006-calidad-equipo/research.md` (R5). Si la corrida 1 original no da 3 de 4, ajustar `m4b` y el extracto y repetir T014; los falsos positivos de corridas reales no obligan a ajustar

**Punto de commit**: `Fijar el valor antes de M3b, M4b y M8 y calibrar los duplicados`

---

## Etapa 5: DoR separado en pasos (US2)

**Prueba independiente**: el Backlog Refinement recorre revisión, criterio 9 y registro, en ese orden, y una story entra en 38 de 40 turnos.

- [X] T017 [US4] [Low] Requisito de las filas de cambios: agregar D20 a `docs/debilidades-agentes.md` (Qué se vio: el hallazgo nuevo de la 005; agenda; Qué se cambia: paso de preguntas con dueño y decisión o razón con plazo; M8; relativa; "menor que 2a"; valor antes de T013; estado "abierta"). Actualizar `tests/test_debilidades_doc.py` (D1 a D20, métricas `^M(?:[1-8]|3b|4b)$`) y `tests/test_cambios_validacion.py` (D1 a D20; `METRICAS` suma M3b, M4b y M8)
- [X] T018 [US2] [Low] Actualizar los pasos esperados del Refinement en `tests/test_agenda.py` y `tests/test_agendas_cadena.py`: "Revisión del DoR" (discusion, sm, `[dev-ana, dev-bruno]`, 1), "Criterio 9 y criterios del PO (DoR)" (discusion, po, `[po, dev-ana]`, 1), "Registro del DoR" (discusion, sm, `[qe, ta, dev-ana, dev-bruno, sm]`, 1), y después "Ready". Comprobar además lo que pide cada texto (FR-009, FR-011): revisión y registro nombran `ver_story`; la revisión pide decir "criterio n"; el registro admite "no cumplido" con lo que falta; `roles/dev/instrucciones.md` lo dice también
- [X] T019 [US2] [Medium] En `ceremonias/refinement.yaml`, reemplazar "Definition of Ready" por los tres pasos del plan (sección 1): revisión cruzada (Ana revisa 4 y 6 y Bruno responde; consultar `ver_story`; decir "criterio n"; no registrar); criterios 1, 2, 3 y 9 entre el PO y Dev Ana (no registrar); registro con reparto fijo (QE 5 y 8; TA 7; Dev Ana 1, 2, 3 y 9; Dev Bruno 4 y 6; SM 10; `ver_story` antes; "no cumplido" es válido y el motivo dice qué falta). Fila en `docs/cambios-validacion.md`: D5, D10; M3b
- [X] T020 [P] [US2] [Medium] Alinear `roles/dev/instrucciones.md` y `roles/dev/conocimiento/refinement-dev.md` con los tres pasos y el reparto ("no cumplido" es válido y el motivo dice qué falta). Fila: D5, D10; M3b
- [X] T021 [P] [US2] [Medium] Alinear `roles/sm/instrucciones.md`, `roles/sm/conocimiento/refinement-sm.md`, `roles/po/instrucciones.md` y `roles/po/conocimiento/refinement-po.md` (el PO participa del criterio 9 y no registra). Revisar que ningún otro `roles/*/conocimiento/refinement-*.md` contradiga el reparto. Una fila por archivo tocado: D5, D10; M3b
- [X] T022 [US2] [Medium] Compensación de turnos (plan, sección 1), solo agendas. **No sacar de ningún paso a `dev-ana`, `dev-bruno` ni `po`.** En `ceremonias/refinement.yaml`, sale solo `sm`: "Ajuste de candidatas" `[po, ta, qe, dev-ana, dev-bruno]`, "Aclaración" `[po, dev-ana, dev-bruno, qe, ta]` (sigue con 2 vueltas) y "Dependencias, riesgos y action items" `[ta, dev-ana, dev-bruno, qe, po]`. En `ceremonias/fundamentos.yaml`, "Aportes" `max_vueltas: 1`. En `ceremonias/cadena.yaml`, `max_turnos: 170` en los dos Refinement y comentario de presupuesto (por story 38 de 40; 4 x 38 + 16 + 1 = 169 <= 170; pedidos estimados por cadena 267 a 487 de 500). Revisar que ningún texto de esos pasos ni el conocimiento del SM le pida intervenir ahí. Actualizar `tests/test_agenda.py`, `tests/test_agendas_cadena.py` y `tests/test_cadena_config.py` (160 a 170). Filas: D5, D20; M3b, M8
- [X] T023 [US2] [Medium] Adaptar `tests/guiones/refinement.yaml` y `tests/guiones/cadena.yaml` a los nombres y turnos nuevos (las entradas `Paso: Definition of Ready` pasan a `Paso: Registro del DoR`; revisar en `agente/proveedores.py` cómo responde un turno sin entrada); agregar en `tests/test_motor_cadena.py` el recorrido de los tres pasos en orden; correr `uv run pytest -m "not lento"` (incluye `tests/test_sala_limpia.py` y `tests/test_conocimiento.py`)

**Punto de commit**: `Separar el DoR en revisión cruzada, criterio 9 y registro`

---

## Etapa 6: Preguntas con dueño (US3)

**Prueba independiente**: el Refinement y la Planning empiezan trayendo las preguntas, y el TA ve lo respondido y lo escribe enseguida.

- [X] T024 [US3] [Low] Actualizar `tests/test_agenda.py` y `tests/test_agendas_cadena.py`: primero en refinement y planning, "Preguntas con dueño" (discusion, sm, `[sm, po, ta]`, 1) y "Registrar respuestas" (documento, ta, `fundamentos.md`). Comprobar lo que piden los textos (FR-014): "decido" o "se decide en ... porque falta ...", y que asignar un dueño no alcanza
- [X] T025 [US3] [Medium] En `ceremonias/refinement.yaml` y `ceremonias/planning.yaml`, agregar los dos pasos: el SM copia las preguntas con dueño; el dueño (PO o TA) responde cada una con "decido: ..." o "se decide en la ceremonia X porque falta Y". En "Registrar respuestas", la decidida pasa a Decisiones citando su número y la pospuesta queda abierta con razón y plazo; sin respuestas, el TA contesta "Paso". Sin decir qué decidir. No se agrega un paso al final de la Planning. Filas: D20; M8
- [X] T026 [US3] [Medium] En `ceremonias/fundamentos.yaml` y `ceremonias/story-writing.yaml` (y en "Actualizar fundamentos" de `ceremonias/refinement.yaml`): formato `- P1: ¿...? (Dueño: PO)`, conservar los números, y la misma regla de decidida o pospuesta. Filas: D20; M8
- [X] T027 [P] [US3] [Medium] Alinear `roles/sm/instrucciones.md`, `roles/po/instrucciones.md`, `roles/ta/instrucciones.md`, `roles/ta/conocimiento/fundamentos-ta.md` y los `planning-*.md` y `refinement-*.md` de sm, po y ta. La regla "decisión o dueño" ya no cierra una pregunta. Respetar el largo que exige `tests/test_conocimiento.py`. Una fila por archivo: D20; M8
- [X] T028 [US3] [Medium] Adaptar `tests/guiones/` a los pasos nuevos y agregar en `tests/test_motor_cadena.py`: el PO ve lo que copió el SM; **el TA ve lo que respondió el PO**; el documento de "Registrar respuestas" reemplaza la copia de la cadena; un "Paso" no la cambia. Correr `uv run pytest -m "not lento"` (incluye sala limpia)

**Punto de commit**: `Traer las preguntas con dueño al Refinement y a la Planning`

---

## Etapa 7: Seguimiento de debilidades (US4)

**Prueba independiente**: los tests del registro pasan con D1 a D20.

- [X] T029 [US4] [Low] En `docs/debilidades-agentes.md`, pasar D5 y D10 a M3b y D19 a M4b, con las metas del plan (sección 6; D19 con tipo `revisión`, sin meta numérica), el valor antes de T013 y T015, y estado "abierta"; actualizar la introducción (M3b, M4b "pares candidatos", M8) y anotar abajo los valores de M3 y M4 y el estado con que cerraron en la 005. D19 no recibe cambios de instrucciones
- [X] T030 [US4] [Low] Revisar que el valor antes de D20 sea "2a: 3; 2b: no aplica (corrida 1: 2)" o lo que dio T013, y correr `uv run pytest -m "not lento"`

**Punto de commit**: `Registrar D20 y pasar D5, D10 y D19 a las métricas nuevas`

---

## Etapa 8: Cierre de código

- [X] T031 [Medium] Correr `uv run pytest` completo (única corrida de los tests lentos) y después `uv run ruff check .`; corregir lo que falle sin tocar el motor (si la causa está en el motor, frenar y consultar). Con esto se cierran las etapas 5, 6 y 7
- [X] T032 [Low] Repetir `equipo medir` sobre las tres corridas y comprobar que da lo mismo que T013 (con los ajustes de T016); revisar que cada archivo cambiado desde el commit `18b4adc` (`git diff --name-only 18b4adc`) tenga su fila en `docs/cambios-validacion.md` cuando corresponda

**Punto de commit**: `Cerrar el código de la spec 006 con todos los tests en verde`

---

## Etapa 9: Corrida real, comparación e informe (US5, US6)

**Requiere** la etapa 8 commiteada. Una sola cadena por día, después de las 05:00, y nada más con el modelo ese día.

- [X] T033 [US5] [Low] [USUARIO] Correr `uv run python scripts/correr_experimento.py` con el mismo modelo (estimado: 267 a 487 pedidos de 500). Si se agota el cupo o se corta, seguir al día siguiente, después de las 05:00, con `--continuar`: solo se repite el eslabón cortado
- [X] T034 [US5] [Low] Medir la cadena nueva y compararla con la corrida 1 (`uv run python -m equipo medir <id> --contra 2026-12-06_11-51-51_cadena`), con 2a y 2b como referencia. Comprobar las metas de no regresión: M1 mayor o igual a 1, M5 igual a 0, M2 y M6 sin bajar; y las de SC-003 y SC-005. Contar los turnos del acta contra lo estimado (plan, sección 1)
- [X] T035 [US5] [Low] [USUARIO] Leer las actas con las preguntas de `quickstart.md` (sección 4), incluidos los pares de M4b
- [X] T036 [US5] [Medium] Escribir en `docs/informe-validacion.md` una sección de la spec 006: corridas, métricas viejas y nuevas, lectura de T035, el resultado de las metas de M1, M2, M5 y M6, M4b como "pares candidatos" (con cuántos son duplicados reales; no como cantidad de duplicados), limitaciones ("detecta paráfrasis cercanas, no todas"; R-8 se escapa; M8 "no aplica" en 2b; una sola corrida si fue una), el efecto de la compensación de turnos y si se repitió la base. La spec 005 queda como estaba
- [X] T037 [US5] [Low] Poner el estado final de D5, D10, D19 y D20 en `docs/debilidades-agentes.md`, completar la columna Commit de `docs/cambios-validacion.md` y correr `uv run pytest -m "not lento"`. Lo que no mejoró no se vuelve a tocar
- [ ] T038 [US6] [Low] [USUARIO] Opcional, solo si sobra cuota y otro día: segunda cadena nueva o repetir la base desde una copia del script fuera del repositorio

**Punto de commit**: `Informar la validación de la spec 006`

---

## Dependencias

```text
etapas 1, 2, 3 → T013 → etapa 5 → etapa 6 → etapa 7 → etapa 8 → etapa 9
T001 → T013
T014, T015, T016 → T029 y el informe
```

- Las etapas 1, 2 y 3 son independientes entre sí, pero comparten `validacion/metricas.py`: se hacen en orden.
- T017 es de US4 y va en la etapa 5: sin D20 en el registro y sin las métricas nuevas en los tests, las filas de cambios de las etapas 5 y 6 dejan `test_cambios_validacion` en rojo.

## Paralelo

- T020 y T021 tocan roles distintos (T021 y T027 comparten archivos: no van juntas).
- En la etapa 6, T027 puede ir junto con T025 y T026.
- T014 y T015 se pueden hacer en la misma sesión de lectura, en paralelo con las etapas 5 y 6.

## Estrategia

**MVP**: etapas 1 a 4 (las métricas). Ya permiten medir las tres corridas sin gastar cuota. Después, un commit por etapa y parada para revisar.
