Validación y endurecimiento de los agentes: medir cómo trabaja el equipo, corregir lo que falla en el proceso y comprobar con una segunda corrida que mejoró.

## Contexto y objetivo
Scrum Agéntico ya prepara un sprint completo de punta a punta (specs 001 a 004). Dos corridas reales con el modelo gratuito `gemini-3.5-flash-lite` mostraron que **el proceso funciona pero el contenido que produce es superficial**:

- Corrida de prueba (06/12, Feature simple): 8 de 8 eslabones, 2 stories a Ready.
- Corrida 1 del experimento (06/12, entrada de PsicoCMS, `actas/2026-12-06_11-51-51_cadena`): 8 de 8 eslabones en 13 minutos, 3 stories a Ready, 16 de 24 puntos. Las 3 decisiones del input coinciden con las del usuario, pero **no llegaron a los criterios de aceptación** (cero `editar_story` en el Refinement), las stories son las tres historias de la entrada sin dividir, y el contexto del modelo se llenó (3 respuestas cortadas y los fundamentos recortados). El informe completo de esa comparación está fuera de este repositorio.

Las debilidades observadas están en `docs/debilidades-agentes.md` (D1 a D19). **Esta spec las trata en cuatro pasos:** (1) poder **medirlas** de forma repetible; (2) **clasificar** cada una según dónde se corrige; (3) **corregir** lo que es del diseño (instrucciones de los roles, agendas, manejo del contexto y motor); (4) **volver a correr** con la misma entrada y el mismo modelo, y comparar antes y después. Lo que siga igual después de corregir es el límite del modelo, y se anota como tal.

**Regla central: se endurece el *cómo* trabajan los agentes, no el *qué* deciden.** Las instrucciones y las agendas dicen cómo se trabaja (leer la Feature, registrar lo decidido, verificar antes de aprobar, proponer casos límite); nunca contienen pistas del dominio de PsicoCMS (principio IV, sala limpia). Quien las escribe conoce `spec.md`, así que hace falta una comprobación automática de que no se cuelen.

Esta spec cumple el principio VI(b) de la constitución (validación de los agentes: casos con resultado esperado, consistencia con N corridas, regresión contra una línea base, bucle de corrección). Como parte de los arreglos son de código (manejo del contexto, una regla del motor), la spec propone **enmendar el principio VI(b)**: hoy dice que al fallar un agente se corrige su especificación y no el código del sistema; debe decir que se corrige primero la especificación (instrucciones, agenda, conocimiento) y que solo cuando la causa demostrada es del sistema (por ejemplo, cuánto texto se le manda al modelo) se corrige el código, con su test.

Usuarios:
- El **usuario humano**, que corre la medición, lee el informe y decide si una corrección vale.
- El **equipo de agentes**, que recibe las instrucciones y las agendas corregidas.

## Historia 1 (P1): medir una corrida
Como usuario, quiero un comando que lea las actas de una cadena y calcule métricas objetivas, para saber en números cómo trabajó el equipo sin leer cientos de turnos.

- Un comando (por ejemplo `uv run python -m equipo medir <id_cadena>`) lee `actas/<id_cadena>/` y escribe `metricas.md` y `metricas.json` en esa carpeta. **No usa ningún modelo**: solo lee los `acta.json` ya guardados. Resultado repetible y gratuito.
- Cada métrica tiene nombre, definición, valor y, si hay una referencia, el valor de referencia. Las primeras métricas (a afinar en la spec y el plan):
  - **M1. Decisiones registradas en el tablero**: por Refinement, cantidad de `editar_story` del PO sobre cada story refinada. Baseline: corrida 1 = 0 de 3 stories; corrida del 05/12 = 1 de 1.
  - **M2. Criterios de aceptación con caso de error o límite**: stories con al menos un escenario que describe un rechazo, error o valor límite, sobre el total de stories (se detecta con un conjunto de palabras de proceso, no de dominio; es una aproximación y se declara como tal).
  - **M3. DoR con variedad**: motivos del DoR distintos entre sí sobre motivos totales (si cada story repite la misma frase para el criterio 9, el valor baja), y cantidad de criterios marcados "no cumplido".
  - **M4. Registros duplicados**: pares de riesgos, dependencias o action items de la misma story con descripción casi igual, y registros de un mismo tema repetidos entre ceremonias (R-5 a R-8 repetían R-1 a R-4).
  - **M5. Contexto recortado**: cantidad de "respuesta cortada" y de ceremonias con "contexto recortado por el límite". Objetivo: cero.
  - **M6. Segunda ronda del planning poker**: stories cuya primera ronda no fue unánime, y cuántas tuvieron segunda ronda. Baseline: corrida 1 = 3 stories no unánimes, 0 con segunda ronda (el motor solo la abre si la distancia supera 2 posiciones de la escala).
  - **M7. Fundamentos sin cerrar**: preguntas abiertas del documento de fundamentos al final de la cadena y si el cierre del SM dice "ninguna" mientras el documento tiene preguntas.
- El comando también compara dos corridas (`medir <id_nueva> --contra <id_base>`) y muestra la diferencia métrica por métrica.
- Las métricas se prueban con actas de ejemplo guardadas como datos de test (las de las corridas del 06/12, sin secretos).

## Historia 2 (P1): clasificar las debilidades y fijar una meta por cada una
Como usuario, quiero que cada debilidad tenga clasificación, corrección prevista, métrica y meta, para que cada arreglo se pueda comprobar y no sea una opinión.

- `docs/debilidades-agentes.md` pasa a tener, por cada una: **dónde se corrige** (instrucciones del rol / agenda / motor o manejo del contexto / límite del modelo), **qué se cambia**, **métrica**, **valor antes** y **meta**.
- Clasificación inicial (a confirmar en la spec):

| Debilidad | Dónde se corrige | Cambio previsto | Métrica |
|---|---|---|---|
| D1, D3: story genérica sin leer la Feature; consulta sin nombrar la story | Instrucciones (PO, QE) y turno | "Antes de escribir o consultar sobre una story, leé la Feature y la story del tablero y nombrala"; el turno trae la story en curso | M1, revisión |
| D2, D15: se dice pero no se registra en el tablero | Instrucciones de todos los roles y agenda de la Aclaración | "Lo que se decide y te corresponde se registra en el tablero en el mismo turno"; la salida de la Aclaración es la story actualizada | M1 |
| D4, D9, D16: Aclaración muda; criterios que copian la entrada | Agenda de la Aclaración e instrucciones del QE y TA | Cada criterio recibe al menos una propuesta de caso límite o error, o una razón de por qué no hace falta | M2 |
| D5, D10: DoR en bloque, criterio 9 sin tratar | Agenda del DoR e instrucciones de los Devs | Verificar en el tablero antes de registrar; "no cumplido" es un resultado válido; los criterios de equipo se hablan antes de registrarse | M3 |
| D6: el TA supone un dato técnico | Instrucciones del TA | Lo que no está dado se registra como pregunta o riesgo | revisión |
| D7, D8: fundamentos sin decidir y sin actualizar | Agenda de Fundamentos | Cada pregunta abierta termina en una decisión o en un dueño; el cierre no puede decir "ninguna" si hay abiertas; los fundamentos se actualizan al final de cada vuelta | M7 |
| D11: el PO pisó criterios al editar | Instrucciones del PO | "Al editar los criterios, partí de los existentes y agregá" | revisión |
| D12: planning poker sin segunda ronda (la regla actual la abre solo con distancia mayor a 2 posiciones) | Agenda y motor | Ante cualquier diferencia, el más bajo y el más alto explican y hay una segunda ronda | M6 |
| D13, D18: contexto lleno | Motor y manejo del contexto | Resumir lo ya cerrado y mandar solo los datos del paso | M5 |
| D14: tope de stories nuevas por corrida | Motor | Decidir la intención y alinear código y comentario | test |
| D17: `informacion_sensible` | Instrucciones del PO y TA | Si la story guarda datos personales se marca sensible; los fundamentos tratan seguridad y datos personales | revisión |
| D19: riesgos genéricos y repetidos | Instrucciones del TA y QE | Un registro por hecho, con la story y el motivo; la dependencia se registra como dependencia | M4 |

- Lo que no mejore después de corregir se marca "límite del modelo" y no se vuelve a tocar en esta spec.

## Historia 3 (P1): corregir instrucciones y agendas
Como equipo, queremos que cada rol sepa cómo trabajar mejor, para que las ceremonias produzcan stories más completas.

- Se actualizan `roles/<rol>/instrucciones.md` y `conocimiento/`, y las agendas de `ceremonias/*.yaml` (`se_espera` de cada paso) según la tabla de la Historia 2.
- **Solo reglas de proceso.** Un test automático falla si un archivo de instrucciones, conocimiento o agenda contiene términos del dominio de PsicoCMS (la lista de términos prohibidos vive en el test, fuera de lo que leen los agentes).
- Cada cambio se registra con la debilidad que ataca (en el commit y en `docs/debilidades-agentes.md`).

## Historia 4 (P1): corregir el motor y el manejo del contexto
Como equipo, queremos que el modelo reciba lo necesario y no más, para que el contexto no se llene.

- El turno de cada ceremonia incluye solo los datos del paso y un resumen de lo ya cerrado, no todo el historial. Los fundamentos entran completos o resumidos de forma explícita, nunca recortados sin aviso.
- La segunda ronda del planning poker cuando la separación es mayor a un paso (D12).
- El tope de stories nuevas queda definido y probado (D14).
- Cada cambio de código tiene su test con el proveedor falso, y la suite completa sigue en verde (incluidas las specs 001 a 004).

## Historia 5 (P1): segunda corrida y comparación antes/después
Como usuario, quiero volver a correr el experimento con la misma entrada y el mismo modelo, para saber qué mejoró.

- Corrida 2: misma entrada (`experimento/spec-001-entrada.md`), mismos requerimientos técnicos, mismo proveedor y modelo (`gemini-3.5-flash-lite`), mismos parámetros. Cambia solo lo que corrigió esta spec.
- Como los modelos no son determinísticos, se corre **al menos dos veces cada versión si la cuota lo permite** (una cadena con 3 stories usa, según el plan de la spec 004, entre 250 y 450 pedidos; el plan gratuito da 500 por día; el consumo real se mira en AI Studio), para ver cuánto varía el resultado de una corrida a otra.
- Un informe con la tabla de métricas de la corrida 1 contra la corrida 2 (y las repeticiones), y la comparación contra `spec.md` y la constitución del oráculo (hecha fuera del repo).
- Cada debilidad queda en un estado: **corregida** (la métrica llegó a la meta), **mejorada**, **sin cambio, límite del modelo** o **empeoró** (se revisa).

## Fuera de alcance
- Cambiar de modelo o de proveedor. El experimento usa uno solo por corrida; probar un modelo más fuerte es una decisión posterior del usuario.
- Un modelo que juzga la calidad de otro (LLM como juez). Todas las métricas son determinísticas; la lectura cualitativa la hace una persona con Claude.
- Jira, interfaz en vivo y otras ceremonias (Daily, Review, Retro).
- Cualquier cambio que agregue conocimiento del dominio de PsicoCMS a los agentes.

## Reglas generales
- Todo en español, nombres de código en español sin acentos ni ñ (constitución).
- Las métricas, sus actas de ejemplo y las instrucciones no contienen secretos ni datos reales.
- Las corridas con modelo real son del usuario, no del agente de código; el plan gratuito no se supera y no se activa facturación.
- Los tests de la validación con modelo real llevan una marca propia de pytest y no corren por defecto (principio VI b).

## Cosas a decidir (preguntas abiertas)
- [NEEDS CLARIFICATION] ¿La meta de cada métrica es un valor fijo (por ejemplo, M1 ≥ 1 por story) o alcanza con "mejora respecto de la corrida 1"?
- [NEEDS CLARIFICATION] ¿Cuántas repeticiones por versión mínimo (una de cada una o dos de cada una)?
- [NEEDS CLARIFICATION] ¿El comando de medición vive en `equipo` (`equipo medir`) o es un script aparte?
