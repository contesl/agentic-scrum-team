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

**Qué no se sabe.** La causa no está comprobada. Una hipótesis es que las agendas de los pasos 2 y 3 dejan pasar sin exigir una mejora, y que un resumen con casi todas las métricas en su meta empuja a conformarse. Según la constitución, lo primero a revisar serían la agenda (`ceremonias/retrospectiva.yaml`) y las instrucciones, y comprobarlo pide otra corrida. Queda registrada como D22, abierta, en `docs/debilidades-agentes.md`.

