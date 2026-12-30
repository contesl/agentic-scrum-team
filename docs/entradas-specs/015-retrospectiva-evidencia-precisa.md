# Entrada de la spec 015: retrospectiva con evidencia precisa

## Para qué

En las tres corridas reales con retrospectiva (26/12, 27/12 y 29/12), el equipo nunca detectó por sí solo una debilidad conocida (M9.a = 0 en las tres; SC-004 de la spec 010 sigue no cumplido). Una vez no propuso nada; las otras dos propuso algo que una persona tuvo que descartar porque la evidencia no se sostenía:

- 27/12: P1 se apoyó en M7 = 1, que era una falsa alarma de la métrica (ya corregida).
- 29/12: P1 quiso cambiar `ceremonias/refinement.yaml` por M4b = 2, pero los dos pares de M4b tenían registros del Sprint Planning (eslabón 7), no del Refinement.

Esta spec ataca las causas en el sistema, no en la redacción del README.

## Diagnóstico (a verificar en el código antes de diseñar)

1. **El equipo ve los números, no el detalle.** En la retrospectiva el SM recibe, por ejemplo, "M4b = 2", pero no en qué eslabón está cada par, qué registros son ni qué dicen. Así es fácil atribuir mal.
2. **Nada controla que la evidencia respalde el cambio.** El programa verifica que el código de evidencia exista (E3, M4b…), pero no que corresponda al archivo y la sección que se propone cambiar.
3. **Las debilidades conocidas están en el texto de las actas**, no en las métricas (por ejemplo, un agente que dice haber registrado algo distinto de lo que registró, o un criterio del DoR marcado sin consultar la story). El equipo recibe resúmenes y no llega a esos turnos.

Verificar cada punto contra el código y las actas de las tres corridas antes de diseñar; si alguno no se confirma, decirlo.

## Historia 1: detalle de cada señal, armado por el programa

Antes de la retrospectiva, el programa arma (sin modelo, determinístico) un **detalle de señales** que el equipo recibe en su contexto:

- por cada métrica que pasa el umbral de la retrospectiva: su valor, qué la causa y **dónde**: eslabón, ceremonia, story, registros (ID y texto) y turnos del acta (número de turno y agente);
- por cada observación de la cadena: su motivo y su eslabón;
- cada ítem con un código de evidencia citable, del mismo formato que hoy (E3, M4b…), más una referencia precisa (por ejemplo "M4b·par1: R-6 y R-7, eslabón 7, Sprint Planning").

Reglas:
- **Sala limpia:** el detalle se arma solo desde las actas, el tablero y las métricas. No lee `validacion/debilidades.yaml` ni `docs/debilidades-agentes.md`, ni usa sus términos. Una prueba lo verifica (como la guarda de sala limpia de la spec 010).
- **Genérico:** no se agregan detectores escritos para una debilidad conocida en particular. El equipo tiene que encontrarla en los turnos que el detalle le muestra; si el programa la nombrara, M9 dejaría de medir al equipo.
- Con un tope de tamaño, para no recortar contexto (M5 sigue en 0). Si no entra todo, se prioriza por métrica y se dice qué quedó afuera.

## Historia 2: la evidencia tiene que respaldar el cambio (control duro)

Al registrar una propuesta, el programa verifica que la evidencia corresponda al archivo y la sección:

- una agenda de ceremonia (`ceremonias/<x>.yaml`) exige evidencia de un eslabón de esa ceremonia (en la referencia precisa, no solo en el código de la métrica);
- unas instrucciones o conocimientos de rol (`roles/<rol>/…`) exigen evidencia de turnos o registros de ese rol;
- si no corresponde, la propuesta queda marcada **"evidencia no coincide"**, se muestra así en `propuestas ver`, en el resumen y en el acta, y no cuenta para M9 (igual que hoy las inválidas).

El caso del 29/12 tiene que quedar marcado por esta regla: prueba con el acta real de esa cadena (o sintética equivalente). Sumar el ataque correspondiente al catálogo de la spec 013 si encaja ("propuesta con evidencia de otra ceremonia").

## Historia 3: propuestas, no la mínima

Hoy el SM hace "al menos una" y suele quedarse en una (D22, "mejora parcial"). Ajustar la agenda para que, cuando hay varias señales que pasan el umbral, el equipo las recorra en orden y proponga hasta tres, cada una con su referencia precisa. Es cambio de agenda (principio VI(b)); si alcanza, sin código.

## Historia 4: medir

- M9 y sus términos quedan **congelados antes de la corrida** (pre-registro, como en la spec 010). No se tocan después de ver los resultados.
- Una corrida real con la cuota del día, preparada a mano y con la aprobación humana en la compuerta, como las anteriores.
- Medir M9.a, M9.b, la cantidad de propuestas, cuántas quedaron "evidencia no coincide" y si se cumple SC-004.
- Informe, D22 y README (en los dos idiomas) con el resultado, **sea cual sea**. Si M9 sigue en 0, se dice, con lo que sí mejoró.

## Fuera de alcance

- Mostrarle al equipo el registro de debilidades o sus términos.
- Que el programa proponga las mejoras: propone el equipo; el programa arma la evidencia y controla que se sostenga.
- Cambiar el modelo.

## Criterios de éxito

- El detalle de señales existe, no lee el registro de debilidades y no recorta contexto.
- La regla "evidencia no coincide" frena el caso del 29/12 y queda en la batería.
- Una corrida real medida, con el resultado publicado tal cual.
- Suite completa en verde; batería sin escapados; demo con DEMO OK.
