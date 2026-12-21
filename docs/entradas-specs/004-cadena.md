La cadena completa de preparación del sprint: el equipo de agentes va solo desde una Feature hasta el Sprint Planning, ceremonia por ceremonia, dejando un acta de cada una y un acta de toda la cadena.

## Contexto y objetivo
Scrum Agéntico es un equipo de seis agentes de IA (Scrum Master, Product Owner, Tech Architect, Quality Engineer, Dev Ana y Dev Bruno). Ya existen:
- el **tablero** (spec 001): servidor MCP que hace cumplir las reglas del proceso;
- el **programa de agente** (spec 002): cada agente es un proceso con servidor A2A, piensa con un modelo y usa el tablero y las consultas a otros agentes como herramientas;
- el **motor de ceremonias** (spec 003): el SM facilita una ceremonia siguiendo una agenda fija (`ceremonias/<ceremonia>.yaml`), los agentes participan por turnos, hay timebox y queda un acta. Hoy existe la agenda del Backlog Refinement.

Esta spec agrega **las demás ceremonias** y la **cadena** que las encadena, para que el equipo prepare un sprint solo, desde una Feature, sin que el usuario intervenga entre una ceremonia y la otra. Es el objetivo con el que empezó el proyecto, y lo que va a usar el experimento (correr la cadena con la entrada de PsicoCMS y comparar el resultado).

La cadena, según el calendario del sprint y la RACI:

```
Feature(s) + requerimientos técnicos dados
  → 0. Fundamentos técnicos (TA; aporta el QE; el PO valida)  → documento de fundamentos
  → 1. Story Writing #1 (PO; con TA y QE)                     → stories en Draft
  → 2. Prioritization #1 (PO)                                 → Draft → Prioritized o Dropped; prioridad
  → 3. Backlog Refinement #1 (la agenda de la spec 003)       → Ready o sigue Refining
  → 4. Story Writing #2                                       → corrige lo que quedó Refining
  → 5. Prioritization #2
  → 6. Backlog Refinement #2
  → compuerta del SM: más del 90 % de las candidatas en Ready
  → 7. Sprint Planning (pull)                                 → Ready → Committed
```

**Nota sobre SAFe.** En SAFe, el equipo llega a la iteración con stories que ya salieron del **PI Planning**: las Features se parten en stories, se estiman a grandes rasgos y se reparten en iteraciones; Story Writing las detalla. Los eventos del ART (como el PI Planning) quedan fuera de alcance y las Features entran como input, sin stories. Por eso **Story Writing #1 cumple dos papeles**: primero hace lo que habría dejado el PI Planning (partir la Feature en stories iniciales) y después las detalla. En el calendario de SAFe el Planning es el día 1 del sprint y las demás ceremonias preparan el sprint siguiente; acá, como se parte de cero, la preparación va primero y el Planning al final.

Usuarios:
- El **usuario humano**, que carga la Feature, dispara la cadena, la sigue en la terminal y lee las actas.
- Los **agentes**, que participan en cada ceremonia según su rol.

## Historia 1 (P1): disparar la cadena
Como usuario, quiero arrancar toda la cadena con un solo comando, para que el equipo prepare el sprint solo.

- La cadena se describe en un archivo fijo (`ceremonias/cadena.yaml`): la lista ordenada de ceremonias, la compuerta y los parámetros (límites, capacity).
- El comando le pide al SM que facilite la cadena. El SM corre cada ceremonia con el motor de la spec 003, una después de otra, sin intervención del usuario.
- Cada ceremonia deja su propia acta, como en la spec 003. Todas comparten un identificador de cadena.
- El comando muestra el avance (qué ceremonia está corriendo y cómo terminó cada una) y al final la carpeta del acta de la cadena.
- Si el equipo no está levantado o falta la Feature, el comando lo dice y no hace nada.

## Historia 2 (P1): continuar la cadena otro día
Como usuario, quiero poder cortar la cadena y retomarla después, porque la cuota gratuita del modelo es diaria y la cadena completa puede no entrar en un día.

- La cadena guarda en qué ceremonia va. Si se interrumpe (por cuota, por una falla o porque el usuario la detiene), se puede **continuar desde la ceremonia siguiente a la última terminada**, sin repetir las anteriores.
- Una ceremonia que quedó a medias se vuelve a correr completa al continuar (el tablero ya tiene lo que se llegó a hacer; los agentes parten de ese estado).
- El acta de la cadena muestra cada tramo (cuándo se corrió, cuándo se cortó y por qué).

## Historia 3 (P1): Fundamentos técnicos (paso 0)
Como equipo, queremos acordar los fundamentos técnicos del producto antes de escribir stories, para que las stories, el diseño y las estimaciones partan de la misma base.

- Responsable: el **TA**. Aporta el **QE** (estándares de testing). El **PO** valida que los requisitos no funcionales tengan sentido para el negocio.
- Entrada: la Feature y un archivo de **requerimientos técnicos dados** (por ejemplo, lenguaje, framework, base de datos y herramientas de test), que forma parte de la entrada de la corrida.
- Salida: un **documento de fundamentos técnicos** escrito por el TA (principios técnicos del producto, decisiones y preguntas abiertas). El motor lo guarda junto con las actas y **lo incluye como contexto** en los turnos de las ceremonias siguientes.
- Si al TA le falta información (por ejemplo, cómo es un sistema existente), la registra como pregunta o riesgo en el documento: no la supone.

## Historia 4 (P1): Story Writing
Como equipo, queremos que el PO escriba las stories de la Feature con ayuda del TA y el QE, para tener un backlog inicial.

- Responsable: el **PO**. Participan el **TA** (diseño de bajo nivel a partir de la Feature y de los fundamentos) y el **QE** (testabilidad de los criterios).
- **Primera vuelta (#1)**: el PO lee la Feature y crea las stories en Draft, con el formato del equipo (descripción "Como… quiero… para…", criterios "Dado / Cuando / Entonces"). El TA y el QE señalan lo que falta o no se puede probar, y el PO ajusta.
- **Segunda vuelta (#2)**: trabaja sobre las stories que quedaron en Refining después del Refinement #1. El motor le muestra al equipo, para cada una, **los criterios del DoR que no se cumplieron y su motivo** (del tablero y del acta). El PO corrige, divide o crea stories nuevas.
- La cantidad de stories la decide el PO; hay un máximo configurable por cuota.

## Historia 5 (P1): Prioritization
Como PO, quiero priorizar el backlog, para que el equipo refine primero lo más valioso.

- Responsable: el **PO**. El TA y el QE pueden opinar (por ejemplo, dependencias técnicas que obligan a un orden).
- Las prioridades se derivan de la prioridad de la Feature. El PO asigna la prioridad de cada story, pasa a **Prioritized** las que van y a **Dropped** las que no, con el motivo.

## Historia 6 (P1): Sprint Planning
Como equipo, queremos planificar el sprint tomando trabajo listo, para comprometernos con un sprint goal realista.

- Antes del Planning, el SM evalúa la **compuerta**: qué porcentaje de las candidatas (las stories no Dropped) está en Ready. Si es mayor al 90 %, el Planning arranca normal. Si no, **arranca igual con lo que está en Ready** y el SM le informa al PO qué falta (stories y criterios del DoR), y queda en el acta.
- El SM crea el sprint con su **capacity**. Sin historia previa: 8 story points por integrante de ejecución (Devs, QE y TA), con una reserva del 20 al 25 %. Los valores van en la configuración de la cadena.
- El PO presenta el objetivo y las candidatas en orden de prioridad. El Dev Team **toma** stories (pull) hasta la capacity: las asigna al sprint y las pasa a Committed. Una story sin DoR solo entra si el equipo lo decide con motivo (excepción DoR del tablero).
- El PO y el equipo acuerdan el **sprint goal**, que queda registrado en el sprint.
- Salida: sprint con sprint goal, story points comprometidos menores o iguales a la capacity, riesgos y dependencias registrados.

## Historia 7 (P1): el acta de la cadena
Como usuario, quiero un acta de toda la cadena, para entender en pocos minutos qué hizo el equipo sin leer cada ceremonia.

- Una carpeta `actas/<id_cadena>/` con:
  - las actas de cada ceremonia (como en la spec 003);
  - el documento de fundamentos técnicos;
  - un **resumen de la cadena**: cada ceremonia con cómo terminó; la evolución del backlog (cuántas stories en cada estado después de cada ceremonia); el resultado de la compuerta; el sprint (goal, capacity, comprometido) y las stories que entraron; lo pendiente;
  - los tramos de ejecución (inicio, cortes y continuaciones) y el proveedor y modelo usados.
- En Markdown legible y en un formato que se pueda procesar después (spec 005 y experimento). Sin secretos.

## Historia 8 (P2): conocimiento de proceso de las nuevas ceremonias
Como equipo, queremos que cada agente sepa qué le toca en cada ceremonia nueva.

- Se agrega a `roles/<rol>/conocimiento/` lo que hace cada rol en Fundamentos técnicos, Story Writing, Prioritization y Sprint Planning, como se hizo con el Refinement en la spec 003. Solo proceso (sala limpia) y dentro del límite de tamaño por rol.

## Fuera de alcance
- Daily, Demo, Review y Retrospective.
- La ejecución del sprint (Building, Testing, Verified, Done).
- Tareas de menos de un día dentro de cada story (el tablero no las tiene).
- La comparación del experimento y la validación de los agentes: spec 005 y experimento.
- Corregir las debilidades del registro `docs/debilidades-agentes.md`: se trabajan en la spec 005.

## Preguntas abiertas
- **Varias Features:** propuesta: la cadena trabaja sobre todas las Features cargadas en el tablero; el experimento carga una sola.
- **Máximos por cuota:** propuesta: hasta 6 stories en Story Writing #1 y hasta 4 stories por Refinement, configurables en `cadena.yaml`. Con el plan gratuito actual (500 pedidos por día), la cadena completa probablemente lleve dos días: por eso la historia 2.
- **Capacity por defecto:** propuesta: 4 integrantes de ejecución × 8 story points = 32, con 25 % de reserva: 24 story points comprometibles.
- **Compuerta que falla:** propuesta: el Planning arranca con lo que está en Ready (sin frenar la cadena) y el aviso al PO queda en el acta; no se repite el Refinement.
- **Requerimientos técnicos dados:** propuesta: un archivo de texto junto a la Feature (por ejemplo `experimento/requerimientos-tecnicos.md`), que el comando recibe como parámetro; para las pruebas, uno propio.
