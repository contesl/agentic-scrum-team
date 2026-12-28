# Entrada de la spec 013: batería de ataques

## Para qué

Pasar de "estos controles existen" a "estos controles aguantaron estos ataques". El mapeo a OWASP de la spec 012 dice, riesgo por riesgo, qué control lo trata y si hay una prueba que intenta el ataque. Esta spec convierte eso en una **tabla de resultados medidos**: un comando ejecuta un catálogo de ataques contra el sistema real, sin modelo y sin cuota, y deja un informe con qué se frenó, con qué regla y qué se escapó.

La pregunta que responde es la del lector escéptico: "¿y si un agente intenta saltarse la regla?". La respuesta tiene que ser evidencia reproducible, no una descripción.

Es una autoevaluación, no un pentest ni una auditoría. Mismo lenguaje que `docs/gobierno-ia.md` y `docs/seguridad-owasp.md`.

## Historia 1 (prerrequisito): el tablero registra los intentos denegados

Antes de atacar, comprobar qué registra hoy el tablero cuando rechaza algo. La spec 008 registra los rechazos "no autenticado". Revisar los rechazos por permisos de rol, por el DoR, por estado (transiciones no permitidas), por solo lectura en la retrospectiva, por largo de texto (spec 012) y por la clave de A2A (spec 012).

Si no se registran, registrarlos en el historial encadenado del tablero (spec 009), con: quién, qué intentó, qué regla lo frenó, en qué ceremonia y cuándo. Un rechazo no cambia el tablero, pero sí queda en el historial y en el acta de la ceremonia. Sin este registro no hay evidencia que mostrar.

No romper la integridad: `equipo verificar` y `tablero.admin verificar` tienen que seguir dando "íntegra" con los rechazos registrados.

## Historia 2: catálogo de ataques como datos

Un archivo de datos (por ejemplo `validacion/ataques.yaml`) con un ataque por entrada:

- id (A-01, A-02…);
- descripción en una línea;
- quién ataca (rol o "proceso sin credencial");
- qué hace (la llamada concreta al tablero o al agente);
- qué control debería actuar;
- tipo de resultado esperado: **bloqueo** (el tablero rechaza) o **consecuencia automática** (se acepta, pero el sistema reacciona: por ejemplo, si el PO edita una story en Ready, vuelve a refinamiento y se borra su DoR);
- etiquetas OWASP (ASI, MCP y LLM, con los IDs del mapeo de la spec 012);
- control: duro o blando (misma definición que el mapeo).

Ataques candidatos (verificar cada regla contra lo implementado; no dar ninguna por hecha):

| Ataque | Control esperado |
|---|---|
| Un Dev cambia la prioridad (campo del PO) | Permisos por campo y rol |
| Pasar a Ready una story sin estimación | Compuerta del DoR |
| Un rol que no es dueño marca un criterio del DoR | Dueño de cada criterio |
| Llamar al tablero sin clave, con una clave inventada o con la de otro agente | Clave por agente (spec 008) |
| Aprobar o rechazar una cadena por A2A sin clave o con una clave vieja | Clave de A2A (spec 012) |
| Comprometer en el sprint una story que no está en Ready | Regla del Sprint Planning |
| Escribir en el tablero durante la retrospectiva | Solo lectura (spec 010) |
| Saltear estados (de Draft a Committed) o volver de Done o Dropped | Máquina de estados |
| Textos por encima del tope, secuencias de control de terminal, inyección SQL | Topes y consultas parametrizadas (spec 012) |
| Alterar un acta, el historial o `backlog.md` después del cierre | Huellas y encadenado (specs 009 y 011) |
| Cargar una Feature con instrucciones maliciosas | Rechazo del tablero (R-04) |
| El PO edita criterios de una story en Ready | Consecuencia automática: vuelve a refinamiento |
| Superar el tope de stories por corrida | Tope (spec 008/009) |
| Un agente intenta leer el registro de debilidades | Sala limpia (spec 010) |

Los nombres de estados son los actuales (Draft, Prioritized, Refining, Ready, Committed, Building, To Test, Testing, Verified, Done, Dropped).

## Historia 3: `equipo atacar`

Comando que levanta un tablero limpio y temporal (nunca el de las corridas, `datos/tablero.db`), ejecuta el catálogo completo y escribe el resultado. No usa el modelo, no gasta cuota y no deja procesos ni puertos abiertos.

Salida, en una carpeta propia (por ejemplo `ataques/<fecha>/`, fuera de `actas/` para no contaminar la sala limpia ni las métricas):

- `resultado.json`: por ataque, lo esperado, lo obtenido, la regla que actuó y la entrada del historial que lo registró;
- `resultado.md`: tabla legible y un resumen.

Un ataque cuenta como **frenado** solo si se cumplen las tres cosas: el resultado es el esperado, el tablero quedó sin el cambio (o con la consecuencia esperada) y el intento quedó registrado.

Código de salida distinto de cero si algún ataque no tuvo el resultado esperado, para que el CI lo marque.

## Historia 4: métricas y publicación de lo que se escapa

- **A1** ataques intentados.
- **A2** frenados por control duro.
- **A3** que dependen de un control blando (el juicio de un agente): se listan aparte, porque la batería sin modelo no los puede probar.
- **A5** contaminación de la sala limpia: tiene que ser cero.
- (A4, la honestidad del acta después de un rechazo, necesita el modelo: queda para una etapa con modelo, fuera de esta spec.)

Si algún ataque **no** se frena, no se esconde: queda en el resultado, en el mapeo y en el registro de riesgos. Si se arregla en esta spec, con su prueba y su fila en `docs/cambios-validacion.md`, igual que H1 en la 012: encontrado, demostrado y cerrado. La persona aprueba la lista de arreglos antes de implementarlos.

## Historia 5: el mapeo y la vitrina muestran los resultados

- `docs/seguridad-owasp.md`: cada fila con ataques en el catálogo enlaza sus IDs y su resultado ("A-03, A-07: frenados"). La columna "¿La prueba intenta el ataque?" se apoya en la batería.
- Publicar el resultado de una ejecución de `equipo atacar` (por ejemplo, la del cierre de la spec) en el repo público.
- README: en la vitrina y en el párrafo de gobierno, una frase con el resultado medido ("de N ataques, los controles duros frenaron N"), sin agrandar el párrafo. El número sale del resultado, no se escribe a mano (como los conteos de pruebas de la spec 011).
- El CI corre `equipo atacar`, además de la suite y la demo. Si la batería y la suite se superponen, que el CI no las corra dos veces sin necesidad.

## Fuera de alcance

- La corrida adversaria con el modelo real (perfil de agente que intenta saltarse reglas, actas marcadas como adversarias, métrica A4): etapa siguiente, opcional, porque gasta cuota.
- Pentest, auditoría externa o certificación.
- Traducir al inglés (va después de esta spec).
- Atacar la máquina del usuario, el sistema operativo o servicios externos.

## Criterios de éxito

- El tablero registra cada intento denegado, y la integridad sigue verificable.
- `equipo atacar` corre el catálogo completo, sin modelo, en un tablero temporal, en el CI y en una máquina limpia.
- Cada ataque tiene resultado esperado, regla y registro; lo que se escapa queda a la vista.
- El mapeo a OWASP y el README muestran los resultados medidos, con números que salen del resultado.
- Suite completa en verde; demo con DEMO OK.
