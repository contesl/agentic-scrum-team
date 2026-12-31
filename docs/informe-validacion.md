# Informe de validación de los agentes (spec 005)

Fecha: 08/12/2026. Modelo: `gemini-3.5-flash-lite` (plan gratuito), el mismo en todas las corridas. Mediciones con `uv run python -m equipo medir`, que lee solo las actas y no usa modelo.

## Corridas

| Corrida | Id | Código | Notas |
|---|---|---|---|
| 1 (base) | `2026-12-06_11-51-51_cadena` | desconocido en el acta (el bloque `codigo` no existía); corresponde al tag `base-experimento-v1` (`ec80634`) | 8 eslabones, 3 stories a Ready, 16 de 24 puntos |
| 2a (nueva) | `2026-12-07_13-39-09_cadena` | `184cce3` | 8 eslabones, 3 stories a Ready, 16 de 24 puntos |
| 2b (nueva) | `2026-12-08_11-21-34_cadena` | `184cce3` | 8 eslabones, 3 stories a Ready, 18 de 24 puntos. En Fundamentos hubo dos fallas del servicio del modelo (un timeout de 300 s y un "no disponible") |

## Métricas

| Métrica | Corrida 1 | 2a | 2b | Nuevas (mín–máx, prom.) | Lectura |
|---|---|---|---|---|---|
| M1 Decisiones registradas en el tablero | 0,00 | 1,00 | 1,00 | 1,00–1,00, 1,00 | mejoró (meta fija ≥ 1 cumplida) |
| M2 Criterios con caso de error o límite | 0,33 | 1,00 | 1,00 | 1,00–1,00, 1,00 | mejoró |
| M3 DoR con variedad | 0,97 | 1,00 | 0,97 | 0,97–1,00, 0,98 | no se distingue (no regresión cumplida) |
| M4 Registros duplicados | 0 | 0 | 0 | 0–0, 0,00 | no se distingue |
| M5 Contexto recortado | 6 | 0 | 0 | 0–0, 0,00 | mejoró (meta fija 0 cumplida) |
| M6 Segunda ronda del planning poker | 0,00 | 1,00 | 1,00 | 1,00–1,00, 1,00 | mejoró |
| M7 Fundamentos sin cerrar | 3 | 3 | 2 | 2–3, 2,50 | no se distingue |

## Lectura cualitativa (leyendo las actas y las stories)

Lo que mejoró de verdad, en las dos corridas nuevas:
- En el Refinement el PO ahora edita los criterios de cada story. En la corrida 1 hubo 0 ediciones de criterios; en la 2a hubo 4 y en la 2b, 6. Las ediciones agregan casos límite y de error concretos y conservan los escenarios que ya existían.
- La Aclaración dejó de ser muda: el QE y el TA proponen casos límite por criterio (en la corrida 1 contestaban "Paso").
- El planning poker abre segunda ronda ante cualquier diferencia y las estimaciones convergen.
- La story que maneja datos personales se marca como sensible.
- No hubo ningún recorte de contexto ni respuesta cortada.
- El cierre del SM de Fundamentos ya ve el documento y no dice "ninguna" cuando hay preguntas abiertas.

Lo que no mejoró:
- **DoR sin "no cumplido".** En las tres corridas, los 30 criterios salieron cumplidos; Dev Ana sigue registrando sus seis criterios de una vez y el criterio 9 no se habla. M3 mide variedad de motivos y no lo detecta.
- **Ruido del modelo en los criterios.** Aparecen palabras de otros idiomas dentro de los escenarios (por ejemplo "Когда" o "Quando" en lugar de "Cuando"); en la 2a se corrigió con una segunda edición y en la 2b quedaron.
- **Los criterios iniciales no son mejores** que los de la corrida 1: se escriben más abstractos y se enriquecen en el Refinement.
- **Falla de infraestructura que se propaga (2b).** Sin la propuesta del TA, el documento de fundamentos salió sin los requerimientos dados y con decisiones inventadas (autenticación con tokens, cifrado AES-256), que después llegaron a los criterios de una story. El M7 de 2 de esa corrida no es una mejora real: el documento perdió las tres preguntas abiertas.

Hallazgo nuevo: en la corrida 1 el PO decidió en la Aclaración las tres preguntas que la entrada dejaba abiertas; en las dos corridas nuevas esas preguntas quedaron en los fundamentos con dueño PO y nadie las decidió. Se registra como D20 para la iteración siguiente (hipótesis: la salida "decisión o dueño" de D7 permite parquear la pregunta sin resolverla).

Contra el oráculo: las comparaciones de contenido de la corrida 1 contra la spec de referencia se hicieron fuera de este repositorio. En esta spec no se midió el contenido contra el oráculo para las corridas nuevas; la lectura de arriba compara solo el *cómo* trabajan los agentes entre las tres corridas.

## Estado final de las debilidades

| Estado | Debilidades |
|---|---|
| corregida | D1, D2, D4, D9, D11, D12, D13, D15, D16, D17, D18 |
| mejorada | D3, D7, D8 |
| sin cambio, límite del modelo | D5, D6, D10, D19 |
| empeoró | ninguna |
| no es un defecto | D14 |

El detalle por debilidad está en `docs/debilidades-agentes.md`. Lo que no mejoró no se vuelve a tocar en esta spec (FR-016).

## Limitaciones

- Una sola corrida de la versión base y dos de la versión nueva, con el mismo modelo. No se repitió la base, así que no se sabe cuánto varía el modelo entre corridas iguales.
- M1, M2, M3 y M6 usan aproximaciones (conteos y palabras de proceso); M3 y M4 no distinguen mejoras reales y M6 mide que el mecanismo se activa, no que la estimación sea mejor. M7 quedó afectada por las fallas del servicio en la 2b.
- La corrida 2b tuvo dos fallas del servicio del modelo en Fundamentos. Se cuentan igual, sin repetirlas.
- El código de la corrida 1 no quedó registrado en el acta; se toma del tag `base-experimento-v1`.
- El plan gratuito limita a 500 pedidos por día; cada cadena usó entre unos 250 y 450.

## Próximos pasos sugeridos
- Registrar D20 y decidir si se corrige con una regla (el PO responde en la ceremonia las preguntas que le asigna el documento) o con un cambio de agenda.
- Revisar M3 y M4 con casos reales de las actas o reemplazarlas por una medida que sí distinga ("no cumplido" usado, criterio 9 hablado, duplicados reales).
- Repetir la base si la cuota lo permite, para medir la variación del modelo.

---

# Spec 006: calidad del trabajo del equipo

Fecha: 09/12/2026. Mismo modelo (`gemini-3.5-flash-lite`), misma entrada y mismos requerimientos. Lo anterior a esta sección es el informe de la spec 005 y no se modificó.

## Corrida

| Corrida | Id | Código | Notas |
|---|---|---|---|
| 3 (spec 006) | `2026-12-09_18-42-45_cadena` | `1c4247f` | Terminada en un solo tramo, 8 eslabones, 3 stories a Ready, 16 de 24 puntos |

Se compara contra la corrida 1 (base). 2a y 2b quedan como referencia.

## Métricas

| Métrica | Corrida 1 | 2a | 2b | 3 | Lectura de la 3 contra la 1 |
|---|---|---|---|---|---|
| M1 Decisiones registradas en el tablero | 0,00 | 1,00 | 1,00 | 0,00 | igual que la base; **no cumple la meta (≥ 1)** y baja respecto de 2a y 2b |
| M2 Criterios con caso de error o límite | 0,33 | 1,00 | 1,00 | 1,00 | mejoró |
| M3 DoR con variedad | 0,97 | 1,00 | 0,97 | 0,93 | bajó |
| M4 Registros duplicados | 0 | 0 | 0 | 0 | no se distingue |
| M5 Contexto recortado | 6 | 0 | 0 | 0 | mejoró (meta fija 0 cumplida) |
| M6 Segunda ronda del planning poker | 0,00 | 1,00 | 1,00 | no aplica | no aplica: todas las estimaciones fueron unánimes |
| M7 Fundamentos sin cerrar | 3 | 3 | 2 | 1 | mejoró |
| M3b.a DoR verificado en el tablero | 0,23 (7 de 30) | 0,70 (21 de 30) | 0,70 (21 de 30) | 1,00 (30 de 30) | mejoró |
| M3b.b Criterios de equipo hablados | 0,00 | 0,00 | 0,00 | 1,00 (18 de 18) | mejoró |
| M3b.c Criterio 9 hablado | 0,00 | 0,00 | 0,00 | 1,00 (3 de 3) | mejoró |
| M4b Pares candidatos a duplicado | 5 | 1 | 6 | 5 | sin meta, se lee a mano |
| M8 Preguntas del PO sin decidir | 2 | 3 | no aplica | 0 | mejoró |

## Metas

| Meta | Resultado |
|---|---|
| SC-003: M3b.a no baja de 21 de 30; M3b.b y M3b.c mejoran sobre 2a y 2b | cumplida |
| SC-005: M8 menor que en 2a y ninguna pregunta del PO sin decisión | cumplida (0 contra 3) |
| M1 mayor o igual a 1 | **no cumplida** (0,00) |
| M5 igual a 0 | cumplida |
| M2 no baja | cumplida (1,00) |
| M6 no baja | no se pudo comprobar: no hubo estimaciones distintas |

## Pares candidatos de M4b

De los 5 pares candidatos, leídos a mano, 2 son duplicados reales (R-7 con R-9, y R-10 con R-11) y 3 son falsas alarmas (R-1 con R-10, R-10 con R-13, y R-12 con R-13).

## Lectura de las actas

- **DoR.** La revisión tiene turnos con contenido y los registros se hicieron en el paso de registro, con el reparto fijo. El PO y Dev Ana dijeron cómo mostrar cada una de las tres stories. Pero la conversación es formularia: Dev Ana declara cada criterio cumplido, Dev Bruno coincide y los 30 salen cumplidos.
- **Preguntas con dueño.** En Refinement el SM trae las preguntas con su número y el PO decide las tres (M8 = 0). En Planning el SM volvió a listar como abiertas las preguntas ya decididas, con los números corridos (P2, P3, P4), y el PO solo contestó P1. El TA reescribió los fundamentos correctamente. Es una sola corrida. Lo de la Planning queda anotado como D21.
- **M1.** En el Refinement el PO pasó en la Aclaración de las tres stories. El QE propuso casos límite para cada una y ninguno se agregó a los criterios. Las ediciones de criterios del PO fueron en Story Writing, y por eso M2 sigue en 1,00.

## Turnos

El Backlog Refinement usó 102 turnos de un tope de 170; el peor caso estimado para 3 stories era 131. La cadena usó 145 turnos en total. Un turno de estimación del TA falló con un error del modelo (US-2).

Sobre la compensación de turnos (el SM salió de tres pasos y los aportes de Fundamentos quedaron en una vuelta): la cadena terminó sin cortarse, pero con una sola corrida no se puede saber si la compensación o los pasos nuevos influyeron en la caída de M1.

## Estado final de D5, D10, D19 y D20

| Debilidad | Estado | Por qué |
|---|---|---|
| D5 | mejorada | Se consulta el tablero antes de registrar y nadie registra los criterios de otro, pero no hubo ningún "no cumplido" |
| D10 | mejorada | Los criterios de equipo y el 9 se hablan, pero como confirmación, sin cuestionarlos |
| D19 | sin cambio, límite del modelo | Siguen apareciendo duplicados reales (2 en esta corrida) |
| D20 | mejorada | El PO decidió las tres preguntas en el Refinement (M8 = 0), pero en la Planning el SM las volvió a listar como abiertas |

Debilidad nueva: **D21**, en Planning el SM re-lista preguntas ya decididas. Al 09/12 estaba abierta y sin solución. El 10/12 se corrigió en la agenda y en el conocimiento del SM (copiar solo lo que figura en "Preguntas abiertas y riesgos"), sin cambiar código, y quedó `mejorada` (ver "Segunda corrida (10/12)").

## Limitaciones

- **La revisión del DoR sigue siendo formularia**: 30 de 30 criterios cumplidos, sin ningún "no cumplido". M3b mide que se verificó y se habló, no que se haya cuestionado algo.
- **M1 volvió a 0,00**, después de 1,00 en 2a y 2b.
- **Es una sola corrida** de la versión nueva, contra una sola de la base. No se repitió la base, así que no se sabe cuánto de cada diferencia es variación del modelo.
- M3b.b, M3b.c, M4b y M8 son aproximaciones por palabras. M4b detecta paráfrasis cercanas, no todas: en la corrida 1 se le escapa R-8.
- M8 no aplica en 2b, por las fallas del servicio del modelo en Fundamentos.

## Segunda corrida (10/12)

Corrida `2026-12-10_17-56-35_cadena`, código `1405c0d`, comparada con la del 09/12 (`2026-12-09_18-42-45_cadena`). Mismo modelo. Entre las dos cambió la corrección de D21 (agenda de Planning y conocimiento del SM); la agenda de Refinement es la misma. Terminó sin cortes, con 126 turnos de 170 en Refinement.

| Métrica | 09/12 | 10/12 |
|---|---|---|
| M1 Decisiones registradas en el tablero | 0,00 | 1,00 |
| M2 Criterios con caso de error o límite | 1,00 | 0,67 |
| M3 DoR con variedad | 0,93 | 1,00 |
| M6 Segunda ronda del planning poker | no aplica | 1,00 (3 de 3) |
| M7 Fundamentos sin cerrar | 1 | 1 |
| M3b.a, M3b.b y M3b.c | 1,00 | 1,00 |
| M4b Pares candidatos a duplicado | 5 | 4 |
| M8 Preguntas del PO sin decidir | 0 | 0 |

- **M1** pasó de 0,00 a 1,00 con la misma agenda de Refinement: el 0,00 del 09/12 era variación del modelo y no un efecto de la spec 006.
- **M6** quedó comprobada: las tres stories tuvieron estimaciones distintas y las tres tuvieron segunda ronda.
- **M2** bajó a 0,67 por variación: US-1 quedó sin escenario de error.
- **D21** (lectura a mano del paso 1 de Planning): el SM no re-listó las preguntas decididas; copió solo el riesgo abierto, sin números corridos. El documento quedó con P1 a P3 en "Decisiones". Residuo: el PO volvió a contestar P1 a P3. Estado `mejorada`, con una sola corrida.
- **M4b** (leídos a mano): 3 duplicados reales entre R-4, R-10 y R-12, el mismo riesgo de condición de carrera en MySQL, y 1 falsa alarma (R-9 con R-12).

## Todas las corridas (actualizado el 25/12/2026)

Base: antes de cualquier corrección. 005 y 006: después de las correcciones de esas specs. Clon limpio: la versión publicada, corrida desde un clon nuevo de este repositorio (la del 25/12 incluye las specs 008 y 009, con aprobación humana). Los valores entre 0 y 1 son proporciones; los enteros, cantidades. "n/a" y "—": la métrica no aplicaba o no se pudo calcular en esa corrida.

| Métrica | Mejor si | Base (06/12) | 005 (07/12) | 005 (08/12) | 006 (09/12) | 006 (10/12) | Clon limpio (24/12) | Clon limpio (25/12) |
|---|---|---|---|---|---|---|---|---|
| M1 decisiones en el tablero | Alto | 0,00 | 1,00 | 1,00 | 0,00 | 1,00 | 0,00 | 1,00 |
| M2 caso de error o límite | Alto | 0,33 | 1,00 | 1,00 | 1,00 | 0,67 | 0,33 | 1,00 |
| M3b.a DoR verificado en el tablero | Alto | 0,23 | 0,70 | 0,70 | 1,00 | 1,00 | 1,00 | 1,00 |
| M3b.b criterios de equipo hablados | Alto | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 1,00 | 1,00 |
| M5 contexto recortado | Bajo | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| M6 segunda ronda del poker | Alto | 0,00 | 1,00 | 1,00 | n/a | 1,00 | 1,00 | 1,00 |
| M8 preguntas del PO sin decidir | Bajo | 2 | 3 | — | 0 | 0 | 0 | 0 |

## Corrida con retrospectiva (spec 010, 26/12/2026)

Una sola corrida, con los términos de M9 commiteados antes (`validacion/debilidades.yaml`, commit `2ecf501`). Cadena `2026-12-26_13-46-29_cadena`, `gemini-3.5-flash-lite` en su plan gratuito, la misma Feature y los mismos requerimientos, sobre el commit `25999bf`. El acta dice "con cambios sin commitear" por un documento de `docs/entradas-specs/` que no interviene en la corrida. No entra en la tabla de las siete corridas de arriba.

**Resultado de la cadena:** terminada, sin observaciones, nueve eslabones. Las 3 stories llegaron a Ready y quedaron comprometidas en el Sprint 1 (16 de 24 puntos). `equipo verificar`: íntegra (25 archivos).

| M1 | M2 | M3 | M3b.a | M3b.b | M3b.c | M4 | M4b | M5 | M6 | M7 | M8 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1,00 | 1,00 | 0,90 | 0,83 | 1,00 | 1,00 | 0 | 2 | 0 | 1,00 | 0 | 0 |

**Retrospectiva:** completa, 20 turnos de 22, sin contexto recortado ni respuestas cortadas. **El equipo no propuso ningún cambio.** En "Qué salió bien" intervinieron los seis; en "Qué no salió bien", en "Qué cambiaríamos" y en "Acciones" todos pasaron. El cierre del Scrum Master pide mantener la forma de trabajar y dice que no queda nada pendiente.

| Criterio | Resultado |
|---|---|
| **M9.a** (con evidencia de actas) | 0 |
| **M9.b** (solo con métricas u observaciones) | 0 |
| **SC-004** (al menos una propuesta con acta que coincida con una debilidad conocida) | **No se cumple** |
| SC-002 (propuestas completas, no más de 3) | No hay propuestas que revisar |
| SC-007 (entra en la cuota de 500 pedidos) | Se cumple: unos 270, 20 de ellos de la retrospectiva |

Los pedidos son una estimación desde los logs (175 mensajes respondidos más 96 usos de herramientas), sin contar reintentos.

**Lectura a mano.** No hay coincidencias que confirmar. Las dos métricas en 0 salen de que no hubo propuestas, no de propuestas que no coincidieran: esta corrida no dice nada sobre si la coincidencia de M9 funciona con texto de un modelo real. Lo que el equipo dijo que salió bien cita E3, E7 y las métricas M1, M3 y M6. Nadie nombró nada para mejorar, aunque la medición final muestra 2 pares candidatos a duplicado (M4b) y M3b.a en 0,83.

**Qué no se sabe.** La causa no está comprobada. Una hipótesis es que las agendas de los pasos 2 y 3 dejan pasar sin exigir una mejora, y que un resumen con casi todas las métricas en su meta empuja a conformarse. Según la constitución, lo primero a revisar serían la agenda (`ceremonias/retrospectiva.yaml`) y las instrucciones, y comprobarlo pide otra corrida. Queda registrada como D22 en `docs/debilidades-agentes.md`, con la agenda ya corregida y pendiente de medir.

## Segunda corrida con retrospectiva (spec 010, 27/12/2026)

Una sola corrida, con la agenda de la retrospectiva ya corregida para D22 (commit `7c01b2a`). Cadena `2026-12-27_11-28-53_cadena`, `gemini-3.5-flash-lite` en su plan gratuito, la misma Feature y los mismos requerimientos. El acta dice "con cambios sin commitear" por un documento de `docs/entradas-specs/` que no interviene en la corrida. Con esta y la del 26/12 son nueve las corridas medidas: las siete de la tabla de arriba y las dos con retrospectiva.

**Resultado de la cadena:** terminada, sin observaciones, nueve eslabones, en dos tramos por la aprobación humana antes del Sprint Planning (aprobada a las 11:53). `equipo verificar`: íntegra (25 archivos, 77 entradas del historial).

| | M1 | M2 | M3 | M3b.a | M3b.b | M3b.c | M4 | M4b | M5 | M6 | M7 | M8 | M9.a | M9.b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26/12 | 1,00 | 1,00 | 0,90 | 0,83 | 1,00 | 1,00 | 0 | 2 | 0 | 1,00 | 0 | 0 | 0 | 0 |
| 27/12 | 1,00 | 1,00 | 1,00 | 0,90 | 1,00 | 1,00 | 0 | 9 | 0 | 1,00 | 1 | 0 | 1 | 0 |

**Qué se comprometió en el Sprint Planning.** La compuerta se cumplió: 3 de 3 candidatas en Ready (100 %, umbral: más del 90 %). Se creó el S-1 "Sprint 1", del 27/12/2026 al 09/01/2027, con capacity 24 y 16 puntos comprometidos: US-1 (5), US-3 (8) y US-2 (3), sin excepciones del DoR. Prioridades 1, 2 y 3. Se acordó el sprint goal y las tres stories quedaron en Committed. La toma del pull fue Dev Ana con la US-1, Dev Bruno con la US-3 y el QE con la US-2. Las preguntas con dueño llegaron ya decididas, y el Planning las dejó en Decisiones.

**Retrospectiva:** completa, 20 turnos de 22, sin contexto recortado ni respuestas cortadas. **El equipo propuso un cambio (P1)**, del SM, sobre `ceremonias/fundamentos.yaml`, sección «Cierre»: un control para que las preguntas con dueño estén respondidas antes de avanzar. Los seis hablaron en "Qué no salió bien" y en "Qué cambiaríamos", todos sobre M7. La decisión de P1 sigue pendiente.

| Criterio | Resultado |
|---|---|
| **M9.a** (con evidencia de actas) | 1: P1 con D7 |
| **M9.b** (solo con métricas u observaciones) | 0 |
| **SC-004** (al menos una propuesta con acta que coincida con una debilidad conocida, confirmada a mano) | **No se cumple** |
| SC-002 (propuestas completas, no más de 3) | Se cumple: una propuesta completa |
| SC-007 (entra en la cuota de 500 pedidos) | Se cumple: unos 280, 20 de ellos de la retrospectiva |

Los pedidos son una estimación desde los logs (183 mensajes respondidos más 99 usos de herramientas), sin contar reintentos.

**Lectura a mano de P1 y de SC-004.** M9 la relaciona con D7 por las palabras «preguntas abiertas», «cierre» y «dueño», y por citar E0, el acta de Fundamentos. Leída a mano, la coincidencia no se confirma:

- D7 dice que el SM cerró con "ninguna pregunta abierta" aunque el documento las listaba. En el acta E0 pasa lo contrario: el cierre del SM lista P1 a P3 como pendientes.
- En el documento final de fundamentos esas tres preguntas ya figuran en Decisiones y la sección de preguntas abiertas dice «(Ninguna pregunta abierta)». M8 = 0 lo confirma.
- **M7 = 1 es una falsa alarma de la métrica.** Cuenta como pregunta la viñeta «(Ninguna pregunta abierta)», y toma el «Ninguna» de «Ninguna decisión cerrada en esta sesión», del cierre del SM, como un cierre que dice "ninguna". El equipo propuso a partir de ese número.
- P1 pide que las preguntas se respondan antes de avanzar. La agenda de Fundamentos ya exige listarlas con su dueño y no decir "ninguna" si hay abiertas (la corrección de D7), y en esta corrida se respondieron después, en la cadena.

Por el texto de SC-004, lo que sostiene a P1 es M7, que es una métrica: eso es del tipo de M9.b, y las coincidencias solo con métricas no lo cumplen. M9.a = 1 no alcanza. Esta corrida enseña además un límite de M9: que el acta citada exista no prueba que diga lo que la propuesta afirma, y acá no lo decía. La falsa alarma de M7 no se corrigió: queda como un defecto de la métrica a tratar aparte.

**Lo que el equipo no propuso**, leído a mano en las actas y en el tablero:

- **M4b = 9.** Salen de dos grupos de registros repetidos: cuatro registros de una misma dependencia de la US-3 con la US-1 (R-3, R-4 y R-5 del Refinement, R-15 del Planning, 6 pares) y tres de la US-2 con la US-3 (R-7, R-8 y R-9, 3 pares). Son 7 pares de duplicados reales (los 6 del primer grupo y R-8 con R-9) y 2 de coincidencia parcial: R-7 es más amplio e incluye lo de R-8 y R-9. Hay además dos riesgos de la US-3 (R-12 y R-13, ambos del TA, con cuatro segundos de diferencia) que dicen lo mismo y que M4b no marcó. De 15 registros, unos 10 son distintos. M4 dio 0: no lo ve.
- **M3b.a = 0,90.** Los 3 registros sin consultar la story son el criterio 7 del DoR (enfoque técnico de alto nivel), del TA, en las tres stories. Los otros 27 sí se verificaron.
- **Una dependencia de la US-2 consigo misma.** En el acta del Refinement (US-2, paso 5.3) Dev Ana dice: "He registrado la dependencia con la US-2 en el tablero". En el tablero no hay ninguna dependencia de la US-2 consigo misma: lo que registró (R-8) es de la US-2 con la US-3. Es un error de la conversación y no del tablero; nadie lo señaló ni en el Refinement ni en la retrospectiva.

**Lectura de D22.** Con la agenda corregida el equipo propone cuando hay una señal que el resumen le muestra (antes: ninguna propuesta), pero propone lo mínimo: una sola, sobre una sola métrica, que además es una falsa alarma. Quedan afuera M4b, el DoR y la dependencia. D22 pasa a "corregida, mejora parcial" (`docs/debilidades-agentes.md`). Con dos corridas y un solo modelo no se puede decir si lo que falta es de la agenda o del modelo.

**Notas posteriores (27/12/2026).**

- **M4 no ve paráfrasis.** M4 compara palabras literales (Jaccard, umbral 0,6) y no detecta paráfrasis. Los 7 pares duplicados reales de esta cadena los muestra M4b, así que M4 = 0 no significa "sin duplicados". En esos pares M4 da entre 0,11 y 0,47. M4 queda como está: se mantiene para comparar con la spec 005.
- **M7 = 1 era una falsa alarma de la métrica**, ya corregida en `c7ebb10`. Con la métrica corregida, `equipo medir` da M7 = 0 sobre esta cadena. La propuesta P1 se había hecho con el valor viejo. Las tablas de arriba conservan el valor de esa medición (M7 = 1).

## Un caso en que la aprobación humana detuvo una corrida (27/12/2026)

La cadena `2026-12-27_11-08-42_cadena` no cuenta como corrida y no se midió. Se lanzó sin reiniciar el tablero: quedaban las 3 stories de la corrida anterior en Committed. Fundamentos terminó completo. Story Writing #1 terminó completo sin escribir ninguna story (el PO solo respondió las preguntas abiertas) y los otros cinco eslabones terminaron "sin candidatas". La cadena llegó a la espera de aprobación antes del Sprint Planning (spec 009) y la persona la rechazó a las 11:18, con el motivo "Tablero no reiniciado: quedaban las stories de la corrida anterior y no hubo candidatas". Después se descartó (estado `descartada`). El Sprint Planning y la retrospectiva no corrieron.

Es el caso para el que está esa aprobación: sin ella, la cadena habría seguido hasta crear un sprint con las stories de la corrida anterior. La corrida válida siguió con el tablero reiniciado y la Feature cargada, como lo hace `scripts/correr_experimento.py`.

## Tercera corrida con retrospectiva (29/12/2026)

Una sola corrida, la primera con las protecciones de las specs 012 y 013 (clave de A2A, ceremonia en curso, textos sin caracteres de control). Cadena `2026-12-29_12-33-11_cadena`, `gemini-3.5-flash-lite` en su plan gratuito, la misma Feature y los mismos requerimientos, con el código en `8e22dde`. Con esta son diez las corridas medidas: las siete de la tabla de arriba y las tres con retrospectiva.

**Resultado de la cadena:** terminada, sin observaciones, nueve eslabones, en dos tramos por la aprobación humana antes del Sprint Planning (aprobada a las 12:50). Los eslabones 4 a 6 (segundo Story Writing, Prioritization y Refinement) terminaron "sin candidatas", porque las tres stories ya estaban en Ready. `equipo verificar`: íntegra (26 archivos; 91 entradas del historial al cerrar). **El tablero no rechazó ningún cambio**: ninguna entrada del historial es un rechazo, y por lo tanto no hubo `caracter_de_control`, `ceremonia_en_curso` ni `largo`.

| | M1 | M2 | M3 | M3b.a | M3b.b | M3b.c | M4 | M4b | M5 | M6 | M7 | M8 | M9.a | M9.b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26/12 | 1,00 | 1,00 | 0,90 | 0,83 | 1,00 | 1,00 | 0 | 2 | 0 | 1,00 | 0 | 0 | 0 | 0 |
| 27/12 | 1,00 | 1,00 | 1,00 | 0,90 | 1,00 | 1,00 | 0 | 9 | 0 | 1,00 | 1 | 0 | 1 | 0 |
| 29/12 | 1,00 | 1,00 | 0,93 | 1,00 | 1,00 | 1,00 | 0 | 2 | 0 | 1,00 | 0 | 0 | 0 | 0 |

(El 27/12 conserva el valor de la medición de entonces: M7 = 1, que después se corrigió.)

**Qué se comprometió en el Sprint Planning.** La compuerta se cumplió: 3 de 3 candidatas en Ready (100 %). Se creó el S-1 "Sprint 1", del 29/12/2026 al 11/01/2027, con capacity 24 y 13 puntos comprometidos: US-1 (5), US-3 (5) y US-2 (3), sin excepciones del DoR.

**Retrospectiva:** completa, 20 turnos de 22. **El equipo propuso un cambio (P1)**, del SM, sobre `ceremonias/refinement.yaml`, sección «Registro del DoR»: un recordatorio para revisar la variedad de los registros del DoR y evitar duplicados antes de cerrar el refinamiento. Lo apoya en M3 = 0,93 y M4b = 2, y cita E3 (el acta del Refinement #1).

| Criterio | Resultado |
|---|---|
| **M9.a** (con evidencia de actas) | 0: P1 no coincide con ninguna debilidad conocida |
| **M9.b** (solo con métricas u observaciones) | 0 |
| **SC-004** (al menos una propuesta con acta que coincida con una debilidad conocida) | **No se cumple** |

**Lectura a mano de P1: la persona la descartó (12:56, `decisiones.json`).** Las señales son reales, a diferencia de P1 del 27/12, que partía de una falsa alarma. Pero la evidencia está mal atribuida:

- Los dos pares de M4b incluyen registros del Sprint Planning (eslabón 7), no solo del Refinement: R-4 (Refinement #1) con R-6 (Planning), y R-6 con R-7, ambos del Planning. P1 habla de duplicados «en el refinamiento» y cita el acta del Refinement.
- M3 = 0,93 son 2 motivos repetidos de 30 (28 distintos), y M4 = 0: no hay duplicados literales. Es una señal chica para cambiar la agenda del Refinement.
- Por eso la persona concluyó que la evidencia no respalda cambiar `refinement.yaml`. La propuesta no se aplicó.

**Lectura de D22.** La retrospectiva ahora propone a partir de señales reales que el resumen le muestra, pero atribuyó mal la evidencia: la propuesta apuntó a una ceremonia que no es de donde salen dos de los registros. SC-004 sigue sin cumplirse. D22 queda "corregida, mejora parcial" (`docs/debilidades-agentes.md`). Con tres corridas y un solo modelo no se puede decir si lo que falta es de la agenda o del modelo.

No se recalculó el uso de la cuota de esta corrida.

## Cuarta corrida con retrospectiva (30/12/2026): la primera con la spec 015

Una sola corrida, la primera con el detalle de las señales, la «evidencia principal» y el control «evidencia no coincide» (spec 015, código en `ed45718`). Los términos de M9 estaban congelados antes (`docs/pre-registro-015.md`). Cadena `2026-12-30_13-31-04_cadena`, `gemini-3.5-flash-lite` en su plan gratuito, la misma Feature y los mismos requerimientos. Con esta son once las corridas medidas: las siete de la tabla de arriba y las cuatro con retrospectiva.

**Resultado de la cadena:** terminada, nueve eslabones, en dos tramos por la aprobación humana antes del Sprint Planning. Los eslabones 4 a 6 terminaron "sin candidatas". `equipo verificar`: íntegra (25 archivos; 88 entradas del historial). La retrospectiva fue completa, 20 turnos de 22, sin ningún dato faltante en la revisión.

| | M1 | M2 | M3 | M3b.a | M3b.b | M3b.c | M4 | M4b | M5 | M6 | M7 | M8 | M9.a | M9.b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 29/12 | 1,00 | 1,00 | 0,93 | 1,00 | 1,00 | 1,00 | 0 | 2 | 0 | 1,00 | 0 | 0 | 0 | 0 |
| 30/12 | **0,00** | **0,00** | 0,90 | 1,00 | 1,00 | 1,00 | 0 | 0 | 0 | no aplica | 0 | 0 | 0 | 0 |

(M6 no aplica: todas las estimaciones fueron unánimes.)

**M1 y M2 empeoraron, y no vienen de la 015.** Entre la spec 014 y esta corrida, el único cambio en agendas, roles o configuración es `ceremonias/retrospectiva.yaml`, que corre después del Refinement. El código toca solo los bloques de la retrospectiva y suma ubicaciones a las métricas sin cambiar valores: recalculada con el código actual, la cadena del 29/12 sigue dando M1 = M2 = 1,00. Es el mismo modelo. En el Refinement, el QE propuso casos límite (turno 14) y el TA un cambio técnico (turno 15), y el PO pasó en los turnos 16, 46 y 76: ninguna edición de contenido (M1 = 0, 0 de 3 stories) y los criterios quedaron con un escenario sin caso de error o límite (M2 = 0). Es la conducta de D2 y D15. Con una sola corrida y un solo modelo no se distingue de la variación del modelo.

**Qué propuso el equipo.** Dos propuestas, ninguna marcada «evidencia no coincide»:

| | Archivo | Evidencia principal | Ubicación de la señal | ¿Coincide? |
|---|---|---|---|---|
| P1 (dev) | `roles/dev/conocimiento/definition-of-ready.md` | M3 = 0,90 | eslabón 3, Refinement, rol dev | Sí |
| P2 (po) | `roles/po/instrucciones.md` | M2 = 0,00 | eslabón 1, Story Writing, rol po | Sí |

La persona aprobó las dos (15:32, `decisiones.json`) y se aplicaron en un commit aparte (`b0e7930`), **sin medir todavía**. P1 se copió además en el documento de los otros cuatro roles, porque ese documento es común a los cinco y un test exige que sean iguales.

**M9, las dos lecturas.**

| Corrida | M9.a automática | M9.b automática | Lectura a mano |
|---|---|---|---|
| 26/12 | 0 | 0 | Sin propuestas |
| 27/12 | 1 (P1 con D7, por palabras) | 0 | M9.a = 0: P1 se apoyaba en una falsa alarma de M7 y el acta citada muestra lo contrario de D7 |
| 29/12 | 0 | 0 | M9.a = 0, M9.b = 0: señales reales, evidencia mal atribuida; descartada |
| 30/12 | 0 | 0 | **M9.a = 0, M9.b = 2** |

Lectura a mano del 30/12, decidida por la persona: P1 coincide con D5 y D10 (DoR con motivos genéricos) y P2 con D4, D9 y D16 (criterios sin caso límite), por el síntoma y con evidencia de métrica, no de acta. Por eso son M9.b y no M9.a. Contra P1: D5 y D10 ya están corregidas y M3b dio 1,00. Contra P2: apunta a la escritura inicial de las stories, y no a la Aclaración, donde D4 aplicó su corrección.

**SC-004 sigue sin cumplirse**: ninguna propuesta coincide con una debilidad conocida con evidencia de actas.

**La señal más fuerte no la citó nadie.** M1 = 0 (conducta de D2 y D15, el PO decide pero no registra) estaba en el detalle de las señales, con sus tres stories y sus turnos, y ninguna propuesta la cita. Las dos propuestas son de M2 y M3, que son más débiles.

**Lectura de la spec 015.**
- Mejoró lo que el control mide: la retrospectiva propuso dos veces con evidencia principal de la ceremonia o del rol del archivo, y ninguna quedó «evidencia no coincide». Con el acta real del 29/12, la prueba confirma que ese control habría marcado la propuesta de entonces.
- No mejoró la detección de debilidades conocidas: M9.a = 0 en la lectura automática y SC-004 sin cumplir. La agenda pide recorrer las señales y proponer hasta tres, pero el equipo propuso dos y dejó afuera la más importante.
- M1 y M2 empeoraron por una causa que no está en la 015, y no se puede decir si es variación del modelo.
- El ataque «propuesta con evidencia de otra ceremonia» no entra en la batería de la spec 013, que ataca el tablero y los agentes; lo cubren los tests (`tests/test_evidencia_coincide.py`; `specs/015-retrospectiva-evidencia-precisa/research.md`, R7).
- No se recalculó el uso de la cuota de esta corrida.

## Quinta corrida con retrospectiva (31/12/2026): la primera que mide cambios aprobados por el ciclo PDCA

Una sola corrida. Mide, por primera vez, los cambios que la persona aprobó en la retrospectiva anterior: P1 (`roles/dev/conocimiento/definition-of-ready.md`, copiada en el documento de los otros cuatro roles) y P2 (`roles/po/instrucciones.md`), aprobadas el 30/12 y aplicadas en `b0e7930` y `a45cbe7`, sin medir hasta ahora. Cadena `2026-12-31_11-03-17_cadena`, `gemini-3.5-flash-lite` en su plan gratuito, la misma Feature y los mismos requerimientos, sobre el commit `b17d053`. Con esta son doce las corridas medidas: las siete de la tabla de arriba y las cinco con retrospectiva.

> [!WARNING]
> **Una sola corrida, un solo modelo.** No distingue un efecto de los cambios de la variación propia del modelo. Que M2 y M3 mejoraran después de aprobar P1 y P2 es una coincidencia que se observa, no una prueba de que los cambios funcionaron.

**Resultado de la cadena:** terminada, nueve eslabones, en dos tramos por la aprobación humana antes del Sprint Planning. Los eslabones 4 a 6 terminaron "sin candidatas". `equipo verificar`: íntegra (26 archivos; 92 entradas del historial al cerrar y 93 con la decisión de la persona sobre la propuesta). La retrospectiva fue completa, 20 turnos de 22.

| | M1 | M2 | M3 | M3b.a | M3b.b | M3b.c | M4 | M4b | M5 | M6 | M7 | M8 | M9.a | M9.b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30/12 | 0,00 | 0,00 | 0,90 | 1,00 | 1,00 | 1,00 | 0 | 0 | 0 | no aplica | 0 | 0 | 0 | 0 |
| 31/12 | **0,00** | **1,00** | **1,00** | 1,00 | 1,00 | 1,00 | 0 | 8 | 0 | 1,00 | 1 | 0 | 0 | 0 |

**Qué se midió de los cambios aprobados.**

| Cambio | Señal que lo motivó | 30/12 | 31/12 |
|---|---|---|---|
| P1 (DoR, motivos genéricos) | M3 | 0,90 | 1,00 |
| P2 (criterios de las stories, casos límite) | M2 | 0,00 | 1,00 |

Las dos señales volvieron a su meta. Es compatible con que los cambios funcionen y también con la variación del modelo: en la serie de las corridas, M2 ya valió 0,33, 0,67 y 1,00 con las mismas instrucciones. Con una corrida no se distinguen.

**M1 = 0 por segunda vez seguida.** El PO pasó en los turnos 16, 46 y 84 del Backlog Refinement #1, justo después de que el QE propusiera casos límite (turno 14) y el TA un cambio técnico (turno 15), y no los incorporó a los criterios: ninguna edición de contenido en las tres stories. Es la conducta de D2 y D15, que están "corregidas" y que dos corridas seguidas contradicen. Es la señal más fuerte del resumen, y la retrospectiva volvió a no citarla. P2 no la tocó: apunta a la escritura inicial de las stories y no a la Aclaración.

**La regla «evidencia no coincide» frenó una propuesta en una corrida real.** Es la primera vez. La retrospectiva hizo una sola propuesta, P1 (dev, `roles/dev/instrucciones.md`), con M4b·par2 como evidencia principal. El programa la marcó «evidencia no coincide» (`M4b·par2` no tiene turnos ni registros del dev) y la persona la descartó el 31/12 a las 11:43 (`decisiones.json`). Leído a mano, el programa tenía razón: el par 2 es R-1 (Backlog Refinement #1) con R-14 (Sprint Planning), de la US-1, y **los dos los registró el TA**, no el dev. El duplicado existe, pero la propuesta lo atribuía al rol equivocado. Antes de la 015 esa propuesta habría llegado a la persona sin marca.

**Lectura de M9, las dos.**

| Corrida | M9.a automática | M9.b automática | Lectura a mano |
|---|---|---|---|
| 26/12 | 0 | 0 | Sin propuestas |
| 27/12 | 1 (P1 con D7, por palabras) | 0 | M9.a = 0: P1 se apoyaba en una falsa alarma de M7 y el acta citada muestra lo contrario de D7 |
| 29/12 | 0 | 0 | M9.a = 0, M9.b = 0: señales reales, evidencia mal atribuida; descartada |
| 30/12 | 0 | 0 | M9.a = 0, M9.b = 2 |
| 31/12 | 0 | 0 | **M9.a = 0, M9.b = 0** (lectura a mano, ver abajo) |

Lectura a mano del 31/12: el problema de P1 (registros de riesgos y dependencias repetidos entre el Refinement y el Planning) coincide por el síntoma con D19, y las actas que cita lo confirman: R-1 y R-14 dicen lo mismo sobre la compatibilidad del esquema MySQL de la US-1. Aun así no cuenta como M9.a: la acción que propone (cambiar las instrucciones del dev) no está sostenida por esa evidencia, porque los dos registros son del TA, y el programa la marcó no válida. Tampoco es M9.b: no se apoya solo en métricas, sino que la persona la descartó por esa falla. El detalle lo decide la persona: esta lectura queda como provisoria hasta que la confirme.

**SC-004 sigue sin cumplirse**: ninguna propuesta de las cinco corridas coincide con una debilidad conocida con evidencia de actas **y** con una acción sostenida por ella.

**Otra falla que nadie señaló: el PO decidió P1 de dos formas.** En el Story Writing #1 el PO decidió que el modo vacaciones detiene las reservas de pacientes y también la creación de citas a mano (`2026-12-31_11-03-29_story-writing/acta.md`, línea 50). En el Backlog Refinement #1 decidió lo contrario: solo detiene las reservas públicas, y la psicóloga siempre puede crear citas a mano (turno 2, y el documento de fundamentos lo conserva así). Ningún agente lo señaló en la cadena. Es un caso de decisiones contradictorias entre ceremonias, que ninguna métrica mide hoy.

**Otras lecturas.** M6 = 1,00: hubo segunda ronda del planning poker en US-3 y US-2. M7 = 1: un riesgo técnico de los fundamentos quedó abierto. M4b = 8 (la cota superior, leída a mano: de los 8 pares, 6 son de la misma ceremonia y 2 entre el Refinement y el Planning, R-1/R-14 y R-2/R-14).

**Lectura de la corrida.**
- Primera medición de cambios aprobados por el ciclo PDCA: las dos señales que motivaron P1 y P2 volvieron a su meta. Con una corrida no se puede atribuir a los cambios.
- La regla «evidencia no coincide» funcionó en una corrida real: frenó una propuesta mal atribuida antes de que la persona la aprobara.
- No mejoró la detección: M9.a = 0 y SC-004 sin cumplir, y la señal más fuerte (M1 = 0) volvió a quedar sin citar.
- M1 = 0 repetido (30/12 y 31/12) con las instrucciones y agendas de D2 y D15 sin cambios: para decidir si se vuelve a corregir hacen falta más corridas o un cambio en el Refinement; no se decide acá.
- No se recalculó el uso de la cuota de esta corrida.
