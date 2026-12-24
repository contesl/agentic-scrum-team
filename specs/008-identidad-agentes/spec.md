# Especificación de la funcionalidad: Identidad por agente

**Rama**: `008-identidad-agentes`

**Creada**: 2026-12-24

**Estado**: Borrador

**Entrada**: `docs/entradas-specs/008-identidad-agentes.md` — que el tablero sepa con certeza quién le habla, para que los permisos por rol no se puedan saltear haciéndose pasar por otro agente.

## Contexto

Hoy el tablero toma la identidad de quien llama de un dato que no lleva ningún secreto: cualquier programa que llegue al tablero puede declararse "po" y el tablero le cree. En la prueba de escala del 23/12 un programa externo creó así una story; el equipo la refinó y la comprometió en el sprint, y el historial la atribuyó al PO.

Esto contradice el principio II de la constitución (los permisos por rol los impone el sistema): las reglas de estados y permisos están bien, pero se apoyan en una identidad que nadie comprueba. Corresponde al riesgo R-03 de `docs/registro-de-riesgos.md` y a la brecha MEASURE 2.7 de `docs/gobierno-ia.md` (también GOVERN 2 y el artículo 15 del EU AI Act).

**Qué no cambia:** las reglas de estados y permisos de la spec 001. Solo cambia cómo se obtiene la identidad.

## Clarificaciones

### Sesión 2026-12-24

- Q: Cuando el tablero rechaza un pedido por identidad, ¿a quién se le atribuye esa entrada del historial? → A: A un actor neutro ("no autenticado"); el nombre que el pedido decía ser figura solo en el motivo.

## Escenarios de usuario y pruebas *(obligatorio)*

### Historia 1 - Claves por agente al levantar el equipo (Prioridad: P1)

El usuario humano levanta el equipo como siempre y, sin configurar nada, cada agente queda con una clave propia que solo él conoce. El tablero conoce las de todos.

**Por qué P1**: sin claves no hay identidad que comprobar; es la base de las demás historias.

**Prueba independiente**: levantar el equipo dos veces seguidas y comprobar que cada agente recibe una clave distinta en cada vez, que ninguna queda escrita en archivos ni se muestra en la terminal, y que las de la primera vez no sirven en la segunda.

**Escenarios de aceptación**:

1. **Dado** un equipo de seis agentes, **cuando** el usuario lo levanta, **entonces** cada agente tiene una clave aleatoria distinta de las de los otros cinco y recibe solo la suya.
2. **Dado** que el equipo se levantó dos veces seguidas, **cuando** se compara, **entonces** las claves de la segunda vez difieren de las de la primera y una clave de la primera se rechaza en la segunda.
3. **Dado** un equipo levantado, **cuando** se revisan `.env`, el repositorio, las actas, los logs y la terminal, **entonces** ninguna clave aparece.

---

### Historia 2 - El tablero comprueba la identidad (Prioridad: P1)

El tablero rechaza todo pedido que no demuestre, con la clave correcta, ser el agente que dice ser.

**Por qué P1**: es el cierre del riesgo R-03.

**Prueba independiente**: con el tablero levantado con claves, hacer pedidos sin clave, con clave inventada y con la clave de otro agente; todos se rechazan.

**Escenarios de aceptación**:

1. **Dado** un pedido que dice ser "po" y no lleva clave, **cuando** llega al tablero, **entonces** se rechaza con un mensaje claro.
2. **Dado** un pedido con una clave que no corresponde a ningún agente, **cuando** llega, **entonces** se rechaza.
3. **Dado** un pedido con la clave del agente "dev-ana" que dice ser "po", **cuando** llega, **entonces** se rechaza.
4. **Dado** un pedido con la clave correcta del PO, **cuando** llega, **entonces** se procesa con las reglas de permisos de siempre.
5. **Dado** cualquier rechazo de identidad, **cuando** se consulta el historial, **entonces** hay una entrada atribuida a un actor neutro ("no autenticado"), con el motivo (que incluye el nombre declarado) y sin la clave recibida, y el tablero no cambió. Ninguna entrada se atribuye al agente suplantado.

---

### Historia 3 - Todo lo que hoy funciona sigue funcionando (Prioridad: P1)

La cadena completa con el modelo falso, la demo sin clave y el CI siguen en verde, y lo que hoy se conecta al tablero además de los agentes (facilitador de ceremonias, scripts de recorrido que leen el historial) sigue funcionando con una identidad válida.

**Por qué P1**: la protección no puede romper el flujo de trabajo del equipo.

**Prueba independiente**: correr la cadena con el modelo falso y la demo sin clave, y comparar con los resultados de antes.

**Escenarios de aceptación**:

1. **Dado** el modelo falso, **cuando** corre la cadena completa, **entonces** termina con las mismas actas y el mismo sprint que antes.
2. **Dado** la demo sin clave, **cuando** se ejecuta, **entonces** informa "DEMO OK".
3. **Dado** el facilitador y los scripts que leen el historial, **cuando** se conectan al tablero, **entonces** lo hacen con una identidad válida con clave (la del agente en cuyo nombre actúan o una propia, a decidir en el plan).
4. **Dado** la carga de la Feature con `tablero.admin`, **cuando** se usa, **entonces** sigue funcionando igual, sin clave.
5. **Dado** el conjunto de pruebas, **cuando** se corre, **entonces** las pruebas del tablero y de los agentes usan claves de prueba propias.

---

### Historia 4 - El ataque de la prueba de escala, como prueba (Prioridad: P1)

El hallazgo del 23/12 queda convertido en pruebas automáticas que se repiten solas.

**Por qué P1**: evita que la brecha vuelva sin que nadie se entere.

**Prueba independiente**: correr las dos pruebas nuevas.

**Escenarios de aceptación**:

1. **Dado** el tablero con claves, **cuando** la prueba hace tres pedidos "como po" (sin clave, con clave inventada, con la clave de otro agente), **entonces** los tres se rechazan, quedan en el historial y no crean ni cambian nada.
2. **Dado** una corrida de la cadena, **cuando** otra prueba busca las claves en actas, logs y salida, **entonces** no aparece ninguna.

---

### Historia 5 - Gobierno actualizado (Prioridad: P1)

Los documentos de gobierno reflejan el cierre del riesgo con su evidencia.

**Por qué P1**: el valor de la spec incluye dejar la trazabilidad de gobierno al día.

**Prueba independiente**: leer los documentos y correr la prueba de gobierno.

**Escenarios de aceptación**:

1. **Dado** `docs/registro-de-riesgos.md`, **cuando** se lee R-03, **entonces** figura como Tratado, con el riesgo residual (por ejemplo, otro programa del mismo usuario en la misma computadora).
2. **Dado** `docs/gobierno-ia.md`, **cuando** se leen MEASURE 2.7, GOVERN 2, el artículo 15 y los principios de seguridad y robustez y de rendición de cuentas, **entonces** citan la nueva evidencia (código y prueba) con su estado actualizado; MEASURE 2.7 puede quedar Parcial mientras falten las pruebas de inyección.
3. **Dado** `docs/ficha-del-sistema.md`, **cuando** se lee, **entonces** ya no dice que la identidad de cada agente no se autentica.
4. **Dado** `tests/test_gobierno_ia.py`, **cuando** se corre, **entonces** pasa.

---

### Casos borde

- El tablero arranca sin claves: no debe arrancar (lo seguro es fallar, no quedar abierto).
- Un agente cae o se reinicia a mano durante una corrida: no recupera su clave (vive solo en su proceso), así que no arranca solo; vuelve a funcionar al volver a levantar el equipo, con claves nuevas. No hay rotación a mitad de corrida.
- Pedido con clave válida de un agente que declara ser otro: se rechaza, igual que una clave inventada.
- Pedido con la clave en blanco o sin el esquema `Bearer`: se rechaza como "sin clave". Con el esquema y una clave que no coincide: se rechaza como "no pudo comprobarse".
- Muchos rechazos seguidos: cada uno deja su entrada en el historial sin degradar el servicio al equipo.
- El mensaje de error no debe permitir deducir si una clave existe o a quién pertenece.
- Equipo detenido y vuelto a levantar: las claves anteriores quedan inservibles.
- Levantar solo algunos agentes: los que no se levantaron no tienen clave válida en esa levantada.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: Al levantar el equipo, el sistema DEBE generar una clave aleatoria distinta para cada agente, nueva en cada levantada, sin dependencias nuevas.
- **FR-002**: Cada agente DEBE recibir solo su clave; el tablero DEBE recibir las de todos.
- **FR-003**: Las claves NO DEBEN escribirse en `.env`, archivos del repositorio, actas, logs ni `datos/`, ni mostrarse en la terminal.
- **FR-004**: Las claves de una levantada anterior NO DEBEN ser válidas en la siguiente.
- **FR-005**: Cada pedido al tablero DEBE llevar la clave del agente; el tablero DEBE deducir la identidad de la clave y compararla de forma segura (tiempo constante).
- **FR-006**: El tablero DEBE rechazar todo pedido sin clave, con clave que no coincide, o cuya clave no corresponde al agente que dice ser.
- **FR-007**: Todo rechazo de identidad DEBE dejar una entrada en el historial atribuida a un actor neutro ("no autenticado"), con el motivo (el nombre declarado figura solo ahí) y sin la clave recibida, y NO DEBE cambiar el estado del tablero.
- **FR-008**: El mensaje de error DEBE ser claro para el agente sin revelar más de lo necesario sobre qué parte falló.
- **FR-009**: El tablero NO DEBE arrancar si no recibe claves.
- **FR-010**: Los componentes que hoy se conectan al tablero además de los agentes (facilitador, scripts de recorrido) DEBEN usar una identidad válida con clave; `tablero.admin` sigue usando la base directamente.
- **FR-011**: Las reglas de estados y permisos de la spec 001 NO DEBEN cambiar.
- **FR-012**: DEBE existir una prueba automática de los tres ataques (sin clave, clave inventada, clave de otro agente) y otra de que ninguna clave aparece en actas, logs ni salida.
- **FR-013**: DEBEN actualizarse `docs/registro-de-riesgos.md` (R-03 Tratado + riesgo residual), `docs/gobierno-ia.md` (MEASURE 2.7, GOVERN 2, art. 15, principios de seguridad y rendición de cuentas) y `docs/ficha-del-sistema.md`.
- **FR-014**: El usuario humano NO DEBE necesitar pasos nuevos para levantar el equipo ni correr cadenas.

### Entidades clave

- **Agente**: uno de los seis roles del equipo (SM, PO, TA, QE, Dev Ana (dev-ana), Dev Bruno (dev-bruno)); tiene una identidad y una clave por levantada.
- **Clave de agente**: secreto aleatorio de una sola levantada; solo la conocen el agente dueño y el tablero.
- **Identidad verificada**: el agente deducido de una clave válida; sobre ella se aplican los permisos por rol.
- **Rechazo de identidad**: entrada del historial atribuida al actor neutro "no autenticado", con el motivo y el nombre declarado, y sin la clave recibida.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Un pedido que dice ser "po" sin clave, con clave inventada o con la clave de otro agente se rechaza en el 100 % de los casos, queda en el historial y no cambia el tablero.
- **SC-002**: La cadena completa con el modelo falso termina igual que antes (mismas actas y mismo sprint) y la demo sin clave dice DEMO OK.
- **SC-003**: Ninguna clave aparece en archivos de `actas/`, `logs/`, `datos/` ni en la salida de la terminal.
- **SC-004**: Dos levantadas seguidas generan claves distintas; una clave de la primera se rechaza en la segunda.
- **SC-005**: Sin dependencias nuevas; la suite de pruebas, el lint y el CI quedan en verde.
- **SC-006**: `docs/gobierno-ia.md` y `docs/registro-de-riesgos.md` quedan actualizados y la prueba de gobierno en verde.

## Supuestos

- El usuario humano corre el equipo en su computadora; el riesgo de otro programa del mismo usuario que lea la memoria o el entorno de los procesos se declara como riesgo residual.
- Los permisos por rol de la spec 001 son correctos y se reutilizan sin cambios.
- Cómo recibe cada proceso su clave sin escribirla en disco, si la clave va en un encabezado nuevo o reemplaza al actual, y qué identidad usan el facilitador y los scripts se deciden en el plan.
- La numeración es 008; la hoja de ruta del segundo kit (Review y Retrospectiva) corre su numeración.

## Fuera de alcance

- Autenticar los mensajes entre agentes (A2A): spec posterior.
- Varios equipos sobre un mismo tablero: spec siguiente, apoyada en esta.
- TLS, certificados, proveedor de identidad o rotación de claves durante una corrida: versión empresarial.
- Proteger contra otro programa del mismo usuario que lea memoria o entorno: riesgo residual declarado.
- Cambiar las reglas de estados y permisos de la spec 001.
