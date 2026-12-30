# Feature Specification: Retrospectiva con evidencia precisa

**Feature Branch**: `015-retrospectiva-evidencia-precisa`

**Created**: 2026-12-30

**Status**: Draft

**Input**: Descripción del usuario en [docs/entradas-specs/015-retrospectiva-evidencia-precisa.md](../../docs/entradas-specs/015-retrospectiva-evidencia-precisa.md): "Retrospectiva con evidencia precisa. En las tres corridas reales con retrospectiva (26/12, 27/12 y 29/12) el equipo nunca detectó por sí solo una debilidad conocida. Esta spec ataca las causas en el sistema: que el equipo vea el detalle de cada señal y no solo el número, que el programa controle que la evidencia respalde el cambio propuesto, que la agenda pida más de una propuesta, y medir el resultado con una corrida real." Sin cambiar el modelo ni gastar cuota (salvo la corrida de la Historia 4).

## Contexto

La retrospectiva (spec 010) cerró el ciclo PDCA, pero en tres corridas reales no cumplió su propósito: M9.a quedó en 0 al leer a mano las tres (en la del 27/12 la coincidencia automática dio 1, y a mano no se confirmó), y SC-004 sigue sin cumplirse. Una vez el equipo no propuso nada; las otras dos propuso algo que la persona tuvo que descartar porque la evidencia no se sostenía:

- 27/12: P1 se apoyó en M7 = 1, una falsa alarma de la métrica (ya corregida).
- 29/12: P1 quiso cambiar `ceremonias/refinement.yaml` por M4b = 2. Los dos pares de M4b tenían un registro del Sprint Planning (eslabón 7): el par R-4/R-6 cruza el Refinement (eslabón 3) y el Planning, y el par R-6/R-7 es solo del Planning. La propuesta citaba además E3, un eslabón de Refinement, así que citar "el eslabón correcto" no alcanzaba para que la evidencia respaldara el cambio.

### Diagnóstico verificado (30/12, contra el código y las actas de las tres cadenas)

| # | Punto de la entrada | Resultado |
|---|---|---|
| 1 | El equipo ve los números, no el detalle | **Confirmado.** El texto de métricas de la retrospectiva es solo "id — nombre: valor"; no dice eslabón, story, registros ni turnos. |
| 2 | Nada controla que la evidencia respalde el cambio | **Confirmado.** Al registrar una propuesta solo se valida que el archivo esté entre los admitidos y que alguna referencia exista en la cadena; no que corresponda a la ceremonia o al rol del archivo. |
| 3 | Las debilidades conocidas están en el texto de las actas, no en las métricas | **Parcialmente confirmado.** El contexto del equipo trae solo resumen, métricas, observaciones y lista de archivos, sin turnos: confirmado. Pero algunas debilidades conocidas sí tienen una métrica asociada (D7 con M7, D19 con M4b, D5/D10 con M3b), así que el detalle debe mostrar dónde está cada señal sin nombrar ninguna debilidad. |

Notas de la verificación: la nota del README sobre "M9.a = 0 en las tres" corresponde a la lectura a mano; el cálculo automático del 27/12 dio 1 (P1 con D7), una coincidencia por palabras que el informe descartó.

## User Scenarios & Testing *(mandatory)*

Las cuatro historias tienen prioridad P1: la spec se entrega completa. Están en orden de dependencia.

### User Story 1 - Detalle de cada señal, armado por el programa (Priority: P1)

Como equipo, queremos recibir en la retrospectiva, para cada métrica que pasa el umbral y para cada observación de la cadena, el detalle de dónde está y qué la causa, para atribuir bien el problema.

**Why this priority**: sin el detalle, el equipo atribuye mal (caso del 29/12) y no llega a los turnos donde están las debilidades.

**Independent Test**: armar la revisión de una cadena real (o sintética) con el modelo falso y comprobar que cada señal que pasa el umbral trae su valor, causa, ubicación y un código citable con referencia precisa.

**Acceptance Scenarios**:

1. **Given** una cadena con una métrica que pasa el umbral de la retrospectiva, **When** el programa arma el contexto, **Then** el detalle incluye valor, causa y dónde: eslabón, ceremonia, story, registros (ID y texto) y turnos del acta (número de turno y agente).
2. **Given** una observación de la cadena, **When** se arma el detalle, **Then** figura su motivo y su eslabón.
3. **Given** cada ítem del detalle, **When** el equipo lo cita, **Then** tiene un código del mismo formato que hoy (E3, M4b…) más una referencia precisa, por ejemplo "M4b·par1: R-6 y R-7, eslabón 7, Sprint Planning".
4. **Given** que el detalle no entra completo en el tope de tamaño, **When** se arma, **Then** se prioriza por métrica, el contexto no se recorta (M5 sigue en 0) y el detalle dice qué quedó afuera.
5. **Given** el armado del detalle, **When** se inspecciona su código y su salida, **Then** no lee `validacion/debilidades.yaml` ni `docs/debilidades-agentes.md`, no usa sus términos y no contiene detectores escritos para una debilidad en particular (una prueba lo verifica, como la guarda de sala limpia de la spec 010).
6. **Given** que algo del detalle no se puede armar, **When** corre la retrospectiva, **Then** la ceremonia corre igual y lo que faltó queda registrado.

---

### User Story 2 - La evidencia tiene que respaldar el cambio (Priority: P1)

Como usuario, quiero que el programa marque las propuestas cuya evidencia no corresponde al archivo y la sección que quieren cambiar, para no tener que descubrirlo yo al leerlas.

**Why this priority**: es el control duro que habría frenado la propuesta del 29/12; no depende del modelo.

**Independent Test**: registrar con el acta real del 29/12 (o una sintética equivalente) la propuesta P1 de esa corrida y comprobar que queda marcada "evidencia no coincide".

**Acceptance Scenarios**:

1. **Given** una propuesta que cambia una agenda de ceremonia (`ceremonias/<x>.yaml`), **When** se registra, **Then** exige que la evidencia que sostiene el problema (la referencia precisa de la señal, no solo el código de la métrica) sea de un eslabón de esa ceremonia.
2. **Given** una propuesta que cambia instrucciones o conocimiento de un rol (`roles/<rol>/…`), **When** se registra, **Then** exige evidencia de turnos o registros de ese rol.
3. **Given** una propuesta cuya evidencia incluye un eslabón de la ceremonia correcta pero cuya señal principal (por ejemplo M4b) se apoya en registros de otra ceremonia, **When** se registra, **Then** queda marcada "evidencia no coincide": citar además un acta del eslabón correcto no alcanza.
4. **Given** una propuesta marcada "evidencia no coincide", **When** la persona la mira, **Then** se muestra así en `propuestas ver`, en el resumen y en el acta, y no cuenta para M9 (igual que las inválidas).
5. **Given** el caso real del 29/12, **When** se corre la prueba, **Then** la P1 de esa cadena queda marcada "evidencia no coincide".
6. **Given** el catálogo de ataques de la spec 013, **When** encaja, **Then** suma el ataque "propuesta con evidencia de otra ceremonia", que la regla frena, y la batería sale sin escapados.

---

### User Story 3 - Propuestas, no la mínima (Priority: P1)

Como usuario, quiero que el equipo recorra todas las señales que pasan el umbral y proponga hasta tres mejoras, cada una con su referencia precisa, en lugar de quedarse en una.

**Why this priority**: hoy el SM hace "al menos una" y suele quedarse en una (D22, "mejora parcial").

**Independent Test**: con el modelo falso y varias señales sobre el umbral, comprobar que la agenda hace recorrerlas en orden y admite hasta tres propuestas, cada una con su referencia precisa.

**Acceptance Scenarios**:

1. **Given** varias señales que pasan el umbral, **When** corre el paso de acciones, **Then** la agenda pide recorrerlas en orden y proponer hasta tres, cada una con su referencia precisa.
2. **Given** una sola señal sobre el umbral, **When** corre el paso, **Then** una propuesta basta.
3. **Given** el cambio de agenda, **When** se revisa, **Then** es un cambio de agenda y no de código (principio VI(b)), salvo que se demuestre que la agenda no alcanza; si hay código, lleva test y fila en `docs/cambios-validacion.md`.

---

### User Story 4 - Medir con una corrida real (Priority: P1)

Como investigador del proyecto, quiero medir si el cambio mejora lo que el equipo detecta, con términos fijados antes de ver los resultados.

**Why this priority**: el proyecto mide el cómo; sin medición esta spec no demuestra nada.

**Independent Test**: comprobar el pre-registro commiteado antes de la corrida, el acta de la corrida real y que el informe publica el resultado.

**Acceptance Scenarios**:

1. **Given** el inicio de la fase de medición, **When** se prepara la corrida, **Then** M9 y sus términos quedan congelados en un commit anterior a la corrida y no se tocan después de ver los resultados.
2. **Given** la cuota diaria gratuita, **When** se corre la cadena real, **Then** se prepara a mano, con el mismo proveedor y modelo registrados en el acta y con la aprobación humana en la compuerta, como las anteriores.
3. **Given** la corrida terminada, **When** se mide, **Then** se informan M9.a, M9.b, la cantidad de propuestas, cuántas quedaron "evidencia no coincide" y si se cumple SC-004 de la spec 010.
4. **Given** el resultado, **When** se publica, **Then** el informe, D22 y el README (en los dos idiomas) lo dicen **sea cual sea**; si M9 sigue en 0 se dice, junto con lo que sí mejoró.

### Edge Cases

- Una propuesta cita varias señales, algunas de la ceremonia correcta y otra no: manda la señal que sostiene el problema; si no se puede determinar cuál, se marca "evidencia no coincide".
- Una propuesta cita solo un acta o una métrica sin referencia precisa (formato antiguo): no coincide con un archivo de ceremonia o de rol.
- Una señal cruza dos ceremonias (el par R-4/R-6 del 29/12 toca el eslabón 3 y el 7): el detalle lo muestra completo y la regla acepta el archivo de cualquiera de las ceremonias implicadas solo si el registro de esa ceremonia es parte de la señal.
- Cadena con muchas señales sobre el umbral: el detalle se recorta por prioridad de métrica y lo omitido se declara; nunca se recorta el resto del contexto.
- Un acta con formato inesperado o sin turnos: el detalle de esa señal queda incompleto y se registra en lo faltante; la retrospectiva corre igual.
- Propuestas sobre archivos de rol cuando la señal no tiene turnos ni registros de ese rol: "evidencia no coincide".
- Cadena sin retrospectiva (desactivada): nada cambia.
- Cuota agotada durante la corrida real: se retoma al día siguiente con `equipo cadena continuar`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Antes de la retrospectiva, el programa MUST armar, sin modelo y de forma determinística, un detalle de señales que el equipo recibe en su contexto.
- **FR-002**: Por cada métrica que pasa el umbral de la retrospectiva, el detalle MUST incluir su valor, qué la causa y dónde: eslabón, ceremonia, story, registros (ID y texto) y turnos del acta (número de turno y agente).
- **FR-003**: Por cada observación de la cadena, el detalle MUST incluir su motivo y su eslabón.
- **FR-004**: Cada ítem del detalle MUST tener un código de evidencia citable en el formato actual (E3, M4b…) y una referencia precisa que lo ubique.
- **FR-005**: El detalle MUST armarse solo desde las actas, el tablero y las métricas; MUST NOT leer `validacion/debilidades.yaml` ni `docs/debilidades-agentes.md` ni usar sus términos, y una prueba MUST verificarlo.
- **FR-006**: El detalle MUST ser genérico: MUST NOT incluir detectores escritos para una debilidad conocida en particular.
- **FR-007**: El detalle MUST tener un tope de tamaño que no recorte el contexto del equipo (M5 sigue en 0); si no entra todo, MUST priorizar por métrica y decir qué quedó afuera.
- **FR-008**: Al registrar una propuesta, el programa MUST verificar que la evidencia que sostiene el problema corresponda al archivo y la sección propuestos, usando la referencia precisa y no solo el código de la métrica.
- **FR-009**: Una propuesta sobre una agenda de ceremonia MUST exigir evidencia de un eslabón de esa ceremonia; una sobre instrucciones o conocimiento de un rol MUST exigir evidencia de turnos o registros de ese rol.
- **FR-010**: Citar además un eslabón correcto MUST NOT bastar si la señal principal de la propuesta se apoya en otra ceremonia (caso del 29/12).
- **FR-011**: Una propuesta cuya evidencia no corresponde MUST quedar marcada "evidencia no coincide", mostrarse así en `propuestas ver`, en el resumen y en el acta, y MUST NOT contar para M9.
- **FR-012**: Una prueba con el acta real del 29/12 (o una sintética equivalente) MUST demostrar que la P1 de esa corrida queda marcada "evidencia no coincide".
- **FR-013**: Si encaja, el catálogo de ataques (spec 013) MUST sumar "propuesta con evidencia de otra ceremonia", y la batería MUST salir sin escapados; si cambia el catálogo se publica un resultado nuevo y se actualizan el README y el mapeo a OWASP.
- **FR-014**: La agenda de la retrospectiva MUST pedir que el equipo recorra en orden las señales sobre el umbral y proponga hasta tres mejoras, cada una con su referencia precisa; el cambio es de agenda (principio VI(b)) y solo se toca código con la causa demostrada, con test y fila en `docs/cambios-validacion.md`.
- **FR-015**: M9 y sus términos MUST quedar congelados en un commit anterior a la corrida real y MUST NOT modificarse después de ver los resultados.
- **FR-016**: La medición MUST informar M9.a, M9.b, cantidad de propuestas, cuántas quedaron "evidencia no coincide" y si se cumple SC-004 de la spec 010, con una única cadena real, un solo proveedor y modelo registrados en el acta, y aprobación humana en la compuerta.
- **FR-017**: El informe de validación, D22 y el README (español e inglés, con sus pruebas de sincronía) MUST publicar el resultado tal cual, aunque M9 siga en 0.
- **FR-018**: Todo lo anterior, salvo la corrida real, MUST funcionar sin modelo real y sin gastar cuota; ningún cambio toca el modelo ni agrega dependencias.
- **FR-019**: Los programas de la retrospectiva (detalle y control) MUST NOT proponer las mejoras: proponen el equipo; el programa arma la evidencia y controla que se sostenga.

### Key Entities

- **Detalle de señales**: texto que el programa arma para el equipo; cada ítem tiene código citable, valor, causa y ubicación precisa (eslabón, ceremonia, story, registros, turnos).
- **Referencia precisa**: ubicación estable de una señal, por ejemplo "M4b·par1: R-6 y R-7, eslabón 7, Sprint Planning".
- **Propuesta**: problema, evidencia, cambio, archivo, sección y dueño (spec 010), con un nuevo estado posible "evidencia no coincide".
- **Pre-registro de M9**: los términos de M9 fijados en un commit anterior a la corrida.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Para el 100 % de las métricas sobre el umbral y de las observaciones de una cadena, el equipo recibe su detalle con código y referencia precisa, y M5 sigue en 0.
- **SC-002**: La guarda de sala limpia confirma que el detalle no lee el registro de debilidades ni usa sus términos, y no contiene detectores de una debilidad en particular.
- **SC-003**: La P1 del 29/12 queda marcada "evidencia no coincide", y ninguna propuesta de ese tipo cuenta para M9.
- **SC-004**: La batería de ataques sale sin escapados y el ataque nuevo, si se suma, queda frenado.
- **SC-005**: Una corrida real medida, con el modelo y proveedor registrados, informa M9.a, M9.b, cantidad de propuestas, cuántas "evidencia no coincide" y si se cumple SC-004 de la spec 010.
- **SC-006**: El resultado se publica tal cual en el informe, D22 y los dos README, también si M9 sigue en 0.
- **SC-007**: Suite completa en verde, lint sin errores, demo con DEMO OK, y una cadena de 3 stories con retrospectiva sigue entrando en la cuota diaria gratuita de 500 pedidos.

## Assumptions

- La retrospectiva y sus propuestas (spec 010), el catálogo de ataques (spec 013) y las métricas M1 a M9 existen y se reutilizan; esta spec no las rediseña.
- Los detalles de dónde está cada señal (eslabón, story, registros, turnos) se obtienen de lo que ya guardan las actas y las métricas; no hace falta una fuente nueva.
- Qué turnos o registros se consideran "de un rol" se decide por el agente que los escribió, tal como figuran en las actas.
- Una sola corrida real no prueba que el resultado se repita: depende del modelo, y se informa tal cual (como en la spec 010).
- La spec 007 (desarrollo del sprint) sigue en pausa; el número de esta spec es 015.
- Los textos del equipo y de la persona están en español; los nombres en el código, en español sin acentos.

## Out of Scope

- Mostrarle al equipo el registro de debilidades o sus términos.
- Que el programa proponga las mejoras.
- Cambiar el modelo, o agregar dependencias.
- Corregir M7 u otras métricas fuera de lo que esta spec necesite (la falsa alarma de M7 ya se corrigió aparte).
