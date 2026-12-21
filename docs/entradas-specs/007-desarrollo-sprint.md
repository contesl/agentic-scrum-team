# Entrada para `/speckit-specify` · Spec 007: Desarrollo del sprint, Daily y aceptación del PO

Rama prevista: `007-desarrollo-sprint`, creada desde `006-calidad-equipo`. Constitución vigente: 1.2.1.

## Contexto

La cadena de preparación termina en la Sprint Planning: el sprint existe, con su capacity y su goal, y las stories tomadas están en Committed y asignadas. Hoy el equipo no ejecuta ese sprint. Esta spec agrega la ejecución del sprint, día por día, hasta el corte de desarrollo y la validación del PO.

Se ejecuta con **tiempo acelerado**: un día del sprint es un paso de un bucle que corre el sistema, no un día real. Un solo comando corre el sprint completo; también se puede correr por tramos y retomar, como la cadena.

**Límite que esta spec deja escrito:** el desarrollo es **simulado**. Los agentes no escriben código ni ejecutan pruebas reales: el sistema reparte el esfuerzo estimado de cada story a lo largo de los días, y los agentes registran las transiciones, narran su avance y declaran impedimentos. El desarrollo real (código en una carpeta aislada, con pruebas que se ejecutan) queda para una spec posterior; la estructura de esta spec debe permitir reemplazar solo la pieza que "hace el trabajo".

## Qué significa correr el sprint

Un bucle sobre los días hábiles del sprint, del día 2 al último (el día 1 fue la Planning). Cada día tiene estas fases, en este orden:

1. **Apertura (el sistema).** Avanza el reloj, suma el avance del día, evalúa las dependencias y aplica los eventos del día si los hay.
2. **Daily (el SM facilita).** Al principio del día, mira lo de ayer. Cada integrante cuenta lo que avanzó, lo que hará y lo que lo bloquea, apoyándose en el tablero. El SM registra cada impedimento con su responsable. Un impedimento que aparece durante la jornada se trata en la Daily del día siguiente. Si no hay impedimentos, el día deja constancia ("Daily sin impedimentos") sin llamar al modelo.
3. **Desarrollo (los Devs).** Cada Dev toma su story (Committed → Building) o sigue con la que tiene, escribe un parte breve del día y, cuando el sistema indica que el desarrollo está completo, la pasa a To Test. Si algo lo traba, marca el bloqueo.
4. **Pruebas (el QE).** Toma una story de To Test (Testing), deja el resultado de sus pruebas por escenario de los criterios de aceptación y la pasa a Verified, o la devuelve a Building. El tablero no pide motivo en esa devolución: el QE lo deja en un registro (action item) de la story.
5. **Revisión del DoD (el equipo).** Por cada story que llegó a Verified, primero se habla y después se registra, como en el DoR: el dueño de la story la muestra, el QE cuenta el resultado de sus pruebas escenario por escenario, y cada responsable dice si cumple los criterios del DoD que le tocan. Después cada uno registra los suyos con `registrar_dod`, verificando antes con `ver_story`. "No cumplido" es un resultado válido.
6. **Aceptación (el PO).** Con los criterios de los demás ya registrados, el PO verifica los criterios de aceptación escenario por escenario, registra el suyo y, si todo se cumple, pasa la story a Done. Si no se cumple, la story queda en Verified con el motivo y se arrastra. Es una aceptación continua: ocurre durante el sprint, no solo al final.
7. **Apoyo (el TA y el PO).** Responden consultas y resuelven los impedimentos que les tocan.
8. **Cierre del día (el sistema).** Guarda el acta del día y el estado del tablero.

**Contexto del día.** El avance por puntos no está en el tablero, que solo guarda estados. Por eso el motor entrega a los agentes un bloque de contexto con el número de día, el avance de cada story (puntos trabajados de desarrollo y de pruebas), los impedimentos abiertos y los días que faltan hasta el corte. Lo que cada agente afirma en la Daily se coteja contra ese bloque y contra el tablero.

## Corte de desarrollo

Los últimos `dias_validacion` días (por defecto 2) se congela el desarrollo: ningún Dev empieza ni sigue stories en Building. Solo se prueba y se valida lo que ya está en To Test, Testing o Verified, y el PO acepta o rechaza lo que llega a Verified.

- Una falla del QE **antes** del corte devuelve la story a Building (transición que el tablero ya permite).
- Una falla del QE **después** del corte también la devuelve a Building, pero ya no se retoma: queda sin terminar y se arrastra.
- Un rechazo del PO, o una story que no llegó a Verified, **no** vuelve a Building: queda sin terminar, con su motivo, y se arrastra al próximo sprint. La mecánica de ese arrastre es de la spec 009.

El bucle termina el último día del sprint, o antes si todas las stories están en Done o en Dropped. Después, el último día, se corren la Sprint Demo y la Retrospectiva (spec 008, fuera de esta).

## Historias de usuario (del operador y del sistema)

**H1 · Correr el sprint (P1).** Como operador, quiero un comando que corra el sprint completo (por defecto) o un tramo (`--dias N`), que guarde el estado después de cada día y retome desde donde quedó, para repartir la cuota diaria. Requiere una cadena terminada con un sprint creado y sus stories en Committed; si no, se rechaza con un motivo claro.

**H2 · Avance por puntos (P1).** Como sistema, quiero llevar por story los puntos de esfuerzo trabajados, sumando cada día el ritmo configurado, con un reparto entre desarrollo y pruebas, para saber cuándo corresponde cada transición. El avance de desarrollo se atribuye al dueño de la story (`asignada_a`) y el de pruebas al QE. Una story bloqueada o con una dependencia sin liberar no suma ese día. Si al empezar no tiene dueño, el Dev libre la toma por pull con `tomar_story`. Solo los Devs toman stories para desarrollarlas; el TA no toma stories, y el QE toma una para probarla (ver pregunta 7). Con variación en cero el resultado es siempre el mismo (reproducible en pruebas con modelo falso); opcionalmente una semilla fija puede variar el ritmo.

**H3 · Impedimentos (P1).** Como equipo, quiero que los impedimentos tengan tres fuentes: (a) las dependencias abiertas entre stories, (b) los bloqueos que un agente declara con `marcar_bloqueo`, (c) eventos opcionales del día. Cada impedimento se sigue con un registro (action item con responsable) y se resuelve cuando su responsable lo marca resuelto en su jornada. Una story bloqueada no avanza. Las dependencias del Refinement se vuelven reales: una story dependiente no avanza hasta que la story de la que depende llegue a un estado configurable (por defecto To Test).

**H4 · Daily al inicio del día (P1).** Como equipo, quiero una Daily facilitada por el SM donde cada integrante habla de lo que figura en el tablero y de lo que lo bloquea, sin afirmar nada que el tablero no muestre. El SM registra los impedimentos y sus responsables. Sin impedimentos, queda constancia sin uso del modelo.

**H5 · Definition of Done (P1).** Como PO, quiero un registro del DoD con sus criterios, con el mismo tratamiento que el DoR: se habla primero, se verifica con `ver_story` y recién entonces se registra, "no cumplido" es válido y el motivo dice qué falta. Cada criterio tiene un dueño que lo registra (ver pregunta 2). El paso Verified → Done exige los criterios cumplidos, como Ready lo exige del DoR. El PO registra al final, después de los demás, y verifica los criterios de aceptación **escenario por escenario**, apoyándose en lo que el QE dejó dicho y registrado.

**H6 · Corte de desarrollo (P2).** Como equipo, quiero el corte descripto arriba, con el número de días de validación configurable.

**H7 · Salidas (P2).** Como operador, quiero un acta por día (con la Daily, lo que cada uno hizo y los cambios del tablero), el registro de impedimentos con su resolución, un cuadro con cuántas stories hay en cada estado al final de cada día y un resumen del sprint (stories en Done, stories sin terminar con su motivo, puntos terminados). Los puntos en Done alimentan la velocidad de la spec 009.

**H8 · Eventos del operador (P3).** Como operador, quiero poder inyectar un evento un día determinado (por ejemplo, un impedimento o una prueba que falla) mediante un archivo de escenario, para que la Daily tenga algo que tratar cuando el desarrollo avanza sin problemas. Es opcional: sin archivo, el sprint corre sin eventos.

## Cambios al tablero (derivados de la revisión del código)

El informe de la revisión del tablero (solo lectura, 11/12) muestra lo siguiente, y de ahí salen los cambios de esta spec:

| Hallazgo | Consecuencia |
|---|---|
| No existe registro del DoD (el DoR tiene herramienta `registrar_dor`, tabla `dor` y constantes `CRITERIOS_DOR` y `DUENOS_DOR`) | Agregar `registrar_dod`, tabla `dod` y constantes equivalentes. Los criterios salen de la sección DoD de `docs/diseno.md` |
| `Verified → Done` lo hace el PO sin condiciones | Exigir los criterios del DoD cumplidos, como el paso a Ready exige el DoR |
| El PO sobre Verified solo puede pasar a Done o a Dropped | Se mantiene: no hay devolución a Building por rechazo del PO en esta spec |
| `asignada_a` es un único dueño, que se asigna cada agente a sí mismo con `tomar_story`; no está ligado a las transiciones | Se mantiene. El motor atribuye el desarrollo al dueño y las pruebas al QE, sin cambiar la asignación |
| `marcar_bloqueo` es informativo, no impide transiciones, y no guarda cómo se resolvió | El bloqueo lo hace cumplir el motor (una story bloqueada no suma avance). La resolución queda en un action item con responsable |
| Las dependencias son texto libre en `descripcion`; no hay campo con la story de la que dependen | Agregar un campo opcional `depende_de` (id de story, validado) en los registros de tipo dependencia. Las agendas de Refinement piden usarlo |
| No se puede registrar el resultado de una prueba por escenario | El QE registra un criterio del DoD de pruebas con el resultado de cada escenario en el motivo. Ver pregunta 3 |

## Parámetros (un YAML, por ejemplo `ceremonias/sprint.yaml`)

`dias_sprint` (10), `dias_validacion` (2), `factor_ritmo` (1,0; multiplica el ritmo derivado de la capacity), `reparto_desarrollo` y `reparto_pruebas` (por ejemplo 60 y 40), `dependencia_libera_en` (por defecto To Test), `variabilidad` (0) y `semilla`. Los valores de ritmo se calibran con datos (ver pregunta 1).

## Fuera de alcance

- Sprint Demo y Retrospectiva (spec 008).
- Segundo sprint, velocidad y mecánica del arrastre al próximo sprint (spec 009).
- Devolver a Building una story rechazada por el PO dentro del mismo sprint.
- Desarrollo real (código y pruebas ejecutadas); Jira; AG-UI; entrada con varias Features.
- Ausencias del equipo (PTO) y cambios de capacity dentro del sprint.

## Restricciones que se mantienen

- Sala limpia: ni los roles, ni las agendas, ni el conocimiento llevan pistas del dominio de la Feature.
- Principio VI(b): las debilidades de los agentes se corrigen primero en las instrucciones y las agendas; el código solo con causa demostrada, prueba y métrica registrada en `docs/cambios-validacion.md`.
- Solo planes gratuitos: 500 pedidos por día, nunca activar facturación. Un día simulado cuesta, según una estimación a medir, unos 25 a 35 pedidos, más unos 12 a 15 por cada story que pasa por la revisión del DoD; el sprint completo, entre 260 y 360. No cabe en el mismo día que una cadena de preparación; el comando debe poder repartirse en varios días con retoma.
- Idioma y nombres: contenido en español, estados en inglés, nombres de código en español sin acentos.
- Reproducibilidad: el reloj es del sistema; las pruebas usan modelo falso y deben dar siempre el mismo resultado con variación en cero.

## Medición (para el plan)

Métricas candidatas, a definir en el plan siguiendo el método de las specs 005 y 006: lo que cada agente dice en la Daily coincide con el tablero; los bloqueos declarados quedan registrados con responsable; los impedimentos tienen resolución; el DoD se habla y se verifica antes de registrarse; los criterios de aceptación se verifican escenario por escenario. Medir con cadenas reales cuando exista el primer sprint corrido.

## Preguntas abiertas

1. **Ritmo por día. Decidido (11/12).** El ritmo diario se deriva de la capacity del primer sprint (convención: 8 puntos por persona en 10 días, con 25 % de reserva), multiplicada por un factor de ajuste (`factor_ritmo`, inicial 1,0) en `ceremonias/sprint.yaml`. El primer sprint de prueba se calibra para que casi todo llegue a Done y una story quede en riesgo, así se ejercita el camino feliz y el arrastre. El ritmo vive en un parámetro y no en el código, para poder reemplazarlo cuando el desarrollo sea real. **Nota para el futuro:** la capacity actual es una convención del primer sprint, porque no hay historia. Con desarrollo real, la capacity se deriva de la velocidad medida (puntos en Done de los sprints anteriores, spec 009 en adelante) y el límite pasa a ser la cuota de pedidos al modelo, no las horas de personas.
2. **Criterios y dueños del DoD. Decidido (11/12), cuatro criterios:** (1) los criterios de aceptación se cumplen, escenario por escenario (PO, registra último); (2) las pruebas se ejecutaron y pasaron, con evidencia (QE); (3) el código fue revisado y no hay defectos críticos (TA); (4) la documentación está al día y la story está lista para desplegar (Dev, dueño actual o último desarrollador según el parte). Se descarta por ahora "datos sensibles protegidos". Con desarrollo simulado, los criterios 3 y 4 se registran sobre el parte de trabajo y no sobre código real: queda escrito como límite. Falta contrastar con el DoD de `docs/diseno.md` y con la experiencia de equipos reales; se puede ajustar en el clarify.
3. **Resultado por escenario.** Los criterios de aceptación son un solo campo de texto y los escenarios no tienen id. ¿Alcanza con que el QE enumere cada escenario en el motivo del criterio 2 del DoD, o conviene identificar los escenarios (por ejemplo por su orden en el texto) para poder verificarlos?
4. **Dependencias existentes.** Los registros de dependencia ya creados en el Refinement son texto libre. ¿Se agrega `depende_de` solo hacia adelante (las agendas lo piden) o se intenta leer los ids "US-n" del texto de los registros existentes?
5. **Quién toma las stories.** Si la Planning ya dejó dueño en cada story, el motor no hace nada. ¿Qué pasa si una story quedó sin dueño y no hay Dev libre?
6. **Fecha de los registros.** El tablero guarda la fecha real de cada cambio, no el día simulado. El día queda en el identificador de la ceremonia (por ejemplo `<id>_sprint-dia-03`) y en el acta; ¿alcanza para el cuadro de evolución?
7. **Un solo dueño por story.** Decidido: el TA no toma stories (apoya y revisa) y solo los Devs toman stories para desarrollarlas; el QE toma una story para probarla. El problema: `asignada_a` guarda un único id, y `tomar_story` del QE lo reemplazaría, con lo que se pierde quién la desarrolló (y a quién se le atribuye el avance de desarrollo). Decidido (práctica de equipo real, tipo Jira): el dueño de la story cambia con el estado, según el rol que le toca (Dev en desarrollo, QE en pruebas, PO en aceptación), y el tablero no lleva registro de quién trabajó antes salvo que la story se desglose en tareas, cada una con su responsable (fuera de alcance aquí). Por eso el QE reemplaza al dueño con `tomar_story`. Como el avance por puntos lo lleva el motor, el parte diario y el acta del día dejan constancia de quién desarrolló y quién probó. Alternativas descartadas por ahora: un campo `probada_por`, o que el QE no use `tomar_story`. Además hay que verificar en las cadenas reales si el TA llegó a tomar alguna story en la Planning y, si pasó, restringirlo en la agenda o en las reglas.
