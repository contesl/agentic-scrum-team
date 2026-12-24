Identidad por agente: que el tablero sepa con certeza quién le habla, para que los permisos por rol no se puedan saltear haciéndose pasar por otro agente.

## Contexto y objetivo
Hoy el tablero toma la identidad del que llama del encabezado `X-Agente` (spec 001, `tablero/configuracion.py`, `resolver_identidad`). Ese encabezado no lleva ningún secreto: cualquier programa que llegue al puerto del tablero puede escribir `X-Agente: po` y el tablero le cree. En la prueba de escala del 23/12 un cliente externo creó así una story; el equipo la refinó y la comprometió en el sprint, y el historial la atribuyó al PO.

Esto contradice el principio II de la constitución (los permisos por rol los impone el sistema): las reglas de estados y permisos están bien, pero se apoyan en una identidad que no se comprueba. Es el riesgo R-03 de `docs/registro-de-riesgos.md` y la brecha MEASURE 2.7 de `docs/gobierno-ia.md`, que también toca GOVERN 2 y el artículo 15 del EU AI Act (robustez y ciberseguridad).

**Objetivo:** cada agente demuestra su identidad con una clave que solo él conoce, generada al levantar el equipo. El tablero deduce la identidad de la clave y rechaza todo pedido sin una clave válida. Las reglas de permisos no cambian: solo cambia cómo se obtiene la identidad.

Usuarios:
- El **usuario humano**, que levanta el equipo y corre las cadenas como hasta ahora, sin pasos nuevos.
- Los **seis agentes**, que mandan su clave en cada llamada al tablero.
- Un **programa ajeno** al equipo, que ya no puede actuar en nombre de un agente.

## Historia 1 (P1): claves por agente al levantar
Como usuario, quiero que el equipo se proteja solo al levantarlo, sin configurar nada.

- `equipo levantar` genera una clave aleatoria distinta para cada agente del equipo, cada vez que se levanta. Se usa la biblioteca estándar (`secrets`), sin dependencias nuevas.
- Cada agente recibe solo su clave; el tablero recibe las de todos. Las claves no se escriben en `.env`, en archivos del repositorio, en actas ni en logs, y no se muestran en la terminal.
- Las claves de una vez anterior no sirven en la siguiente.

## Historia 2 (P1): el tablero comprueba la identidad
Como equipo, queremos que el tablero rechace a quien no demuestra ser un agente del equipo.

- Cada pedido al tablero lleva la clave del agente. El tablero obtiene la identidad de la clave, la compara de forma segura (tiempo constante) y, si falta, no coincide o no corresponde al agente que dice ser, rechaza el pedido.
- El rechazo deja una entrada en el historial con el motivo, como los rechazos actuales, sin la clave recibida.
- Un rechazo de identidad no cambia nada en el tablero.
- El mensaje de error para el agente es claro y no revela qué parte falló más allá de lo necesario.

## Historia 3 (P1): todo lo que hoy funciona sigue funcionando
Como usuario, quiero que la cadena, la demo y las pruebas sigan andando igual.

- La cadena completa con el modelo falso, `scripts/demo_sin_clave.py` y el CI quedan en verde.
- Lo que hoy se conecta al tablero además de los agentes (por ejemplo el facilitador de ceremonias y los scripts de `scripts/` que leen el historial) se resuelve en el plan: o usan la clave del agente en cuyo nombre actúan, o se define una identidad propia con su clave. `tablero.admin` usa la base directamente y no cambia.
- Las pruebas del tablero y de los agentes usan claves de prueba propias.

## Historia 4 (P1): el ataque de la prueba de escala, como prueba
Como usuario, quiero que el hallazgo del 23/12 quede convertido en una prueba que se repite sola.

- Una prueba levanta el tablero con claves, hace un pedido con `X-Agente: po` sin clave, otro con una clave inventada y otro con la clave de otro agente. Los tres se rechazan, quedan en el historial y no crean ni cambian nada.
- Otra prueba comprueba que ninguna clave aparece en actas, logs ni salida de la cadena.

## Historia 5 (P1): gobierno actualizado
Como usuario, quiero que el cierre del riesgo se vea en los documentos de gobierno.

- `docs/registro-de-riesgos.md`: R-03 pasa a Tratado, con el riesgo residual que quede (por ejemplo, otro programa del mismo usuario en la misma computadora).
- `docs/gobierno-ia.md`: MEASURE 2.7, GOVERN 2, el artículo 15 y los principios de seguridad y robustez y de rendición de cuentas citan la nueva evidencia (código y prueba) y actualizan su estado. MEASURE 2.7 puede quedar Parcial mientras falten las pruebas de inyección.
- `docs/ficha-del-sistema.md`: se quita el límite "la identidad de cada agente no se autentica".
- `tests/test_gobierno_ia.py` sigue en verde.

## Criterios de éxito
- SC-001: un pedido con `X-Agente: po` sin clave, con clave inventada o con la clave de otro agente se rechaza en el 100 % de los casos, queda en el historial y no cambia el tablero.
- SC-002: la cadena completa con el modelo falso termina igual que antes (mismas actas y mismo sprint en `tests/test_cadena_punta_a_punta.py`), y `demo_sin_clave.py` dice DEMO OK.
- SC-003: ninguna clave aparece en archivos de `actas/`, `logs/`, `datos/` ni en la salida de la terminal.
- SC-004: dos `equipo levantar` seguidos generan claves distintas; una clave del primero se rechaza en el segundo.
- SC-005: sin dependencias nuevas; `uv run pytest` y `uv run ruff check .` en verde; CI en verde.
- SC-006: `docs/gobierno-ia.md` y `docs/registro-de-riesgos.md` actualizados y `tests/test_gobierno_ia.py` en verde.

## Fuera de alcance
- Autenticar los mensajes entre agentes (A2A). Queda para una spec posterior.
- Varios equipos sobre un mismo tablero (identificador de equipo, aislamiento): es la spec siguiente y se apoya en esta.
- TLS, certificados, un proveedor de identidad o rotar claves durante una corrida: corresponden a la versión empresarial.
- Proteger contra otro programa del mismo usuario que lea la memoria o el entorno de los procesos: se declara como riesgo residual.
- Cambiar las reglas de estados y permisos de la spec 001.

## Preguntas para el plan
- Cómo recibe cada proceso su clave sin escribirla en disco (por ejemplo, variable de entorno del proceso hijo o entrada estándar al arrancar) y qué pasa si el tablero arranca sin claves: lo seguro es que no arranque.
- Si la clave va en un encabezado nuevo (por ejemplo `Authorization: Bearer`) o reemplaza a `X-Agente`.
- Qué identidad usan el facilitador y los scripts de recorrido.
- Numeración: es la primera spec de la etapa 2 de gobierno. Si Spec Kit le asigna el 008, la hoja de ruta del segundo kit (Review y Retrospectiva) corre su numeración.
