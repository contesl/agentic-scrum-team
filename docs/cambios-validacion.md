# Registro de cambios de la validación de agentes

Cada cambio de instrucciones, agenda o código de la spec 005 lleva su fila: el archivo tocado, la debilidad de `docs/debilidades-agentes.md` que ataca, la métrica que lo comprueba y el commit.
Se completa a medida que se corrige; una fila por cambio.

| Archivo | Debilidad | Métrica | Commit |
|---|---|---|---|
| `agente/entorno.py`, `.env.example` (`MAX_CARACTERES_CONTEXTO` 24000, `MAX_ENTRADAS_HISTORIAL` 6) | D13 | M5 | 94bc38c |
| `agente/herramientas.py`, `agente/__main__.py` (`ver_story` con las últimas N entradas de historial y `historial_nota`) | D13 | M5 | 94bc38c |
| `ceremonia/contexto.py` (orden de recorte features, requerimientos, fundamentos; marcas sin ruta; bloque `cerradas`) | D13, D18 | M5 | 94bc38c |
| `ceremonia/agenda.py` (contexto `cerradas` válido solo con un paso `por_story`) | D18 | M5 | 94bc38c |
| `ceremonia/agenda.py`, `ceremonia/motor.py` (`segunda_ronda_desde` en la agenda, validado, y guardado en `limites` del acta) | D12 | M6 | 872abdb |
| `ceremonia/motor.py` (`abre_segunda_ronda` según `segunda_ronda_desde`; la discusión nombra al más bajo y al más alto) | D12 | M6 | d2062eb |
| `ceremonia/motor.py` (bloque `cerradas` desde los resultados de la corrida) | D13, D18 | M5 | d2062eb |
| `ceremonia/motor.py`, `ceremonia/contexto.py` (pasos `documento` finales reservados frente al timebox; `fundamentos` siempre en su turno) | D8 | M7 | d2062eb |
| `ceremonias/refinement.yaml`, `ceremonias/cadena.yaml` (`segunda_ronda_desde: 1`, contexto `cerradas`, Refinement con 160 turnos) | D12 | M6 | d2062eb |
| `ceremonia/cadena.py` (todo eslabón que produce `fundamentos.md` reemplaza la copia de la cadena) | D8 | M7 | 98bc437 |
| `roles/po/instrucciones.md` (leer antes de escribir, registrar lo decidido, no pisar criterios, datos personales) | D1, D2, D11, D15, D17 | M1, revisión | d7695c9, ecb98e8 |
| `roles/qe/instrucciones.md` (story nombrada, casos límite o de error, un registro por hecho) | D3, D4, D9, D16, D19 | M2, M4, revisión | d7695c9 |
| `roles/ta/instrucciones.md` (no suponer, cerrar preguntas, actualizar fundamentos, datos personales, un registro por hecho) | D6, D7, D8, D17, D19 | M4, M7, revisión | d7695c9, ecb98e8 |
| `roles/dev/instrucciones.md` (DoR verificado y hablado antes de registrar) | D5, D10 | M3 | d7695c9, ecb98e8 |
| `roles/sm/instrucciones.md` (DoR verificado y hablado; no cerrar con preguntas abiertas) | D5, D7, D10 | M3, M7 | d7695c9, ecb98e8 |
| `ceremonias/refinement.yaml` (casos límite y story actualizada, DoR verificado, un registro por hecho, paso Actualizar fundamentos) | D2, D4, D5, D8, D9, D10, D15, D16, D19 | M1, M2, M3, M4, M7 | ecb98e8 |
| `ceremonias/fundamentos.yaml` (preguntas con decisión o dueño, datos personales) | D7, D17 | M7, revisión | ecb98e8 |
| `ceremonias/planning.yaml` (un registro por hecho, sin repetir) | D19 | M4 | ecb98e8 |
| `ceremonias/story-writing.yaml` (leer antes de escribir, datos personales, paso Actualizar fundamentos) | D1, D8, D17 | M1, M7, revisión | ecb98e8 |
| `ceremonia/acta_cadena.py` (campo `codigo` y su línea en `resumen.md`) | ninguna | revisión | 66b5471 |
| `ceremonia/cadena.py`, `ceremonia/facilitador.py` (`leer_codigo` al iniciar la cadena) | ninguna | revisión | 66b5471 |
| `ceremonia/motor.py`, `ceremonia/contexto.py` (el cierre de una agenda que escribe los fundamentos los recibe, en su versión más reciente) | D7 | M7 | cac63cb |
| `validacion/__init__.py` (instrumentación: paquete de la medición) | ninguna | revisión | 4325614 |
| `validacion/lector.py` (instrumentación: lee las actas) | ninguna | revisión | 4325614 |
| `validacion/metricas.py` (instrumentación: calcula M1 a M7) | ninguna | revisión | 4325614 |
| `validacion/informe.py` (instrumentación: informe y comparación) | ninguna | revisión | 4325614 |
| `equipo/__main__.py` (instrumentación: comando `medir`) | ninguna | revisión | 4325614 |
| `scripts/correr_experimento.py` (instrumentación: corre el experimento y lo mide) | ninguna | revisión | 66b5471 |
| `pyproject.toml` (configuración: solo registra la marca `modelo_real`) | ninguna | revisión | 4325614 |
| `validacion/metricas.py` (instrumentación, spec 006: M4b, pares candidatos a duplicado) | ninguna | revisión | 7e43b18 |
| `validacion/informe.py` (instrumentación, spec 006: metas informativas, que se leen a mano) | ninguna | revisión | 7e43b18 |
| `validacion/lector.py` (instrumentación, spec 006: lee los logs de los agentes para M3b) | ninguna | revisión | 7e43b18 |
| `validacion/metricas.py` (instrumentación, spec 006: M3b, DoR verificado y hablado) | ninguna | revisión | 7e43b18 |
| `validacion/lector.py` (instrumentación, spec 006: lee los fundamentos de cada eslabón para M8) | ninguna | revisión | 7e43b18 |
| `validacion/metricas.py` (instrumentación, spec 006: M8, preguntas del PO sin decidir) | ninguna | revisión | 7e43b18 |
| `ceremonias/refinement.yaml` (spec 006: revisión del DoR, criterio 9 y registro separados, con reparto fijo) | D5, D10 | M3b | 015a443 |
| `roles/dev/instrucciones.md`, `roles/dev/conocimiento/refinement-dev.md` (hablar antes de registrar, verificar, no cumplido) | D5, D10 | M3b | 015a443 |
| `roles/sm/instrucciones.md`, `roles/sm/conocimiento/refinement-sm.md` (el SM registra solo el 10) | D5, D10 | M3b | 015a443 |
| `roles/po/conocimiento/refinement-po.md` (el PO habla los criterios 1, 2, 3 y 9) | D5, D10 | M3b | 015a443 |
| `roles/ta/conocimiento/refinement-ta.md`, `roles/qe/conocimiento/refinement-qe.md` (nombre del paso de registro) | D5, D10 | M3b | 015a443 |
| `ceremonias/refinement.yaml`, `ceremonias/fundamentos.yaml`, `ceremonias/cadena.yaml` (spec 006: sin el SM en tres pasos, una vuelta de Aportes, tope 170) | D5, D20 | M3b, M8 | 015a443 |
| `ceremonias/refinement.yaml`, `ceremonias/planning.yaml` (spec 006: preguntas con dueño y registro de respuestas) | D20 | M8 | 015a443 |
| `ceremonias/fundamentos.yaml`, `ceremonias/story-writing.yaml` (spec 006: preguntas numeradas; un dueño no las cierra) | D20 | M8 | 015a443 |
| `roles/sm/instrucciones.md`, `roles/sm/conocimiento/refinement-sm.md`, `roles/sm/conocimiento/planning-sm.md` (traer las preguntas) | D20 | M8 | 015a443 |
| `roles/po/instrucciones.md`, `roles/po/conocimiento/refinement-po.md`, `roles/po/conocimiento/planning-po.md` (contestar o posponer con razón) | D20 | M8 | 015a443 |
| `roles/ta/instrucciones.md`, `roles/ta/conocimiento/refinement-ta.md`, `roles/ta/conocimiento/planning-ta.md`, `roles/ta/conocimiento/fundamentos-ta.md` (numerar y registrar respuestas) | D20 | M8 | 015a443 |
| `ceremonias/planning.yaml`, `roles/sm/conocimiento/planning-sm.md`, `roles/sm/conocimiento/refinement-sm.md` (el SM copia solo las preguntas abiertas, con su número original; nada de "Decisiones"; se comprueba leyendo el paso 1 del acta de Planning, con M8 de apoyo) | D21 | revisión, M8 | pendiente |
| `tablero/claves.py` (spec 008, R-03: identidad por clave; generar, leer y comparar en tiempo constante) | ninguna | revisión | ea0109c |
| `tablero/configuracion.py`, `tablero/servidor_mcp.py` (spec 008, R-03: el tablero deduce la identidad de la clave; rechazo como "no autenticado"; no arranca sin claves) | ninguna | revisión | ea0109c |
| `equipo/lanzador.py` (spec 008, R-03: genera y reparte una clave por agente en el entorno de cada proceso) | ninguna | revisión | dd63ecf |
| `agente/__main__.py`, `agente/configuracion.py`, `agente/entorno.py`, `agente/herramientas.py`, `ceremonia/facilitador.py` (spec 008, R-03: el agente toma su clave del entorno y la manda en cada pedido; el registro la oculta) | ninguna | revisión | dd63ecf |
| `scripts/recorrido_equipo.py`, `scripts/recorrido_ceremonia.py`, `scripts/recorrido_quickstart.py` (spec 008, R-03: los recorridos leen la base en solo lectura o levantan su tablero con claves propias) | ninguna | revisión | d740ea2 |
| `tablero/integridad.py`, `tablero/almacen_sqlite.py`, `tablero/almacen.py` (spec 009, R-06: cada entrada del historial con el hash de su contenido encadenado con el de la anterior; migración de columnas) | ninguna | revisión | 0b3c556 |
| `tablero/servicio.py`, `tablero/servidor_mcp.py` (spec 009, R-06: lectura `ver_integridad` para el ancla del historial) | ninguna | revisión | 0b3c556 |
| `ceremonia/huellas.py`, `ceremonia/acta_cadena.py`, `ceremonia/cadena.py`, `ceremonia/acta.py` (spec 009, R-06: huellas de las actas y ancla al cerrar la cadena; archivos siempre con salto de línea LF) | ninguna | revisión | 0b3c556 |
| `tablero/admin.py`, `equipo/__main__.py`, `ceremonia/motor.py`, `ceremonia/facilitador.py` (spec 009, R-06: comandos `verificar` del historial y de las actas) | ninguna | revisión | 0b3c556 |
| `ceremonia/observaciones.py`, `ceremonia/cadena.py`, `ceremonia/acta_cadena.py`, `ceremonia/motor.py`, `ceremonia/facilitador.py`, `equipo/__main__.py` (spec 009, R-02: las cinco comprobaciones del resultado y el estado `terminada con observaciones`) | ninguna | revisión | 0cd450c |
| `scripts/recorrido_cadena.py`, `scripts/correr_experimento.py` (spec 009, R-02: tratan una cadena con observaciones como cadena con problemas) | ninguna | revisión | 0cd450c |
| `ceremonias/cadena.yaml`, `ceremonia/cadena.py`, `ceremonia/acta_cadena.py` (spec 009, R-02: aprobación humana antes del Sprint Planning, activada por defecto; estado `esperando aprobación`) | ninguna | revisión | eed5028 |
| `ceremonia/facilitador.py`, `agente/servidor_a2a.py`, `agente/bucle.py` (spec 009, R-02: el SM aplica `aprobar` y `rechazar`) | ninguna | revisión | eed5028 |
| `tablero/servicio.py`, `tablero/admin.py`, `equipo/__main__.py` (spec 009, R-02: `cadena aprobar` y `cadena rechazar`, con la decisión del usuario en el historial, una sola vez por espera) | ninguna | revisión | eed5028 |
| `scripts/recorrido_cadena.py`, `scripts/correr_experimento.py` (spec 009, R-02: aprueban con el comando) | ninguna | revisión | eed5028 |
| `ceremonia/acta.py`, `ceremonia/acta_cadena.py` (spec 009, R-04: marca de contenido generado por IA, con proveedor y modelo, al principio de cada acta y resumen) | ninguna | revisión | 7338e4c |
| `ceremonia/huellas.py`, `equipo/__main__.py` (spec 009, R-06: `verificar` no compara `metricas.json`, `metricas.md`, `comparacion.json` ni `comparacion.md`, derivados que `equipo medir` escribe después del cierre, y lo dice) | ninguna | revisión | pendiente |
| `ceremonia/agenda.py`, `ceremonia/cadena.py`, `ceremonia/contexto.py`, `ceremonia/motor.py`, `ceremonia/facilitador.py`, `tablero/servicio.py` (spec 010, base: la retrospectiva como eslabón de la cadena, de solo lectura sobre el tablero) | ninguna | revisión | f2f6c22 |
| `ceremonia/retrospectiva.py`, `ceremonias/retrospectiva.yaml`, `ceremonias/cadena.yaml`, `ceremonias/planning.yaml`, `roles/sm/agente.yaml` (spec 010, US1: la ceremonia y lo que el equipo ve de la cadena) | ninguna | revisión | f2f6c22 |
| `ceremonia/retrospectiva.py`, `ceremonia/motor.py`, `ceremonia/acta.py`, `ceremonia/acta_cadena.py`, `ceremonia/huellas.py`, `ceremonias/retrospectiva.yaml`, `equipo/__main__.py`, `tablero/admin.py`, `tablero/servicio.py` (spec 010, US2: propuestas y decisión de la persona) | ninguna | revisión | adbbece |
| `validacion/metricas.py`, `validacion/informe.py`, `validacion/debilidades.yaml` (spec 010, US3: métrica M9; M5 sin la retrospectiva) | ninguna | revisión | 2ecf501 |
| `scripts/recorrido_cadena.py` (spec 010, US4: el recorrido valida las agendas de la cadena y comprueba las propuestas) | ninguna | revisión | 4f8cc60 |
| `ceremonias/retrospectiva.yaml` (en Qué no salió bien no se pasa; en Acciones, al menos una propuesta si una métrica pasa el umbral de la retrospectiva o M4b es mayor que 0) | D22 | revisión | 7c01b2a |
| `ceremonia/facilitador.py` (spec 010: `equipo cadena iniciar` se niega si el tablero ya tiene stories en cualquier estado, con el conteo por estado y los comandos para reiniciar o continuar; prueba en `tests/test_cadena_comando.py`) | ninguna | revisión | c7ebb10 |
| `validacion/metricas.py` (spec 010: M7 no cuenta la viñeta «(Ninguna pregunta abierta)» como pregunta ni «Ninguna decisión cerrada» como un cierre que dice "ninguna"; sobre la cadena `2026-12-27_11-28-53_cadena` pasa de 1 a 0 y el resto de las métricas de las 9 cadenas medidas no cambia) | ninguna | M7 | c7ebb10 |
| `tests/test_equipo.py` (spec 010: `test_vence_el_tiempo_de_arranque` con procesos falsos y el tablero que nunca está listo, para que no dependa de que el tablero tarde más de un segundo) | ninguna | revisión | c7ebb10 |
| `ceremonia/backlog.py`, `ceremonia/huellas.py` (spec 011, US1 y US2: el backlog de una cadena reconstruido solo desde sus actas, con la línea de la retrospectiva fuera de la huella) | ninguna | revisión | e13a34e y 857bf3b |
| `ceremonia/cadena.py`, `ceremonia/acta_cadena.py`, `equipo/__main__.py`, `scripts/recorrido_cadena.py` (spec 011, US3: la cadena escribe `backlog.md` al cerrar y lo avisa en `resumen.md` si no puede; `equipo backlog <id>`; `equipo propuestas aprobar` y `descartar` ponen al día la línea de la retrospectiva; el recorrido lo comprueba) | ninguna | revisión | e13a34e, 857bf3b y ae5f14b |
| `scripts/contar_pruebas.py` (spec 011, US6: los números de pruebas de README y CLAUDE.md salen de `pytest --collect-only`) | ninguna | revisión | 3b40bc6 |
| `agente/servidor_a2a.py`, `agente/cliente_a2a.py`, `agente/herramientas.py`, `ceremonia/facilitador.py`, `agente/__main__.py`, `agente/configuracion.py`, `agente/entorno.py`, `tablero/claves.py`, `equipo/lanzador.py`, `equipo/__main__.py` (spec 012, H1, hallazgo del mapeo a OWASP: el servidor A2A de cada agente no autenticaba, y un POST sin credencial rechazó una cadena en espera; ahora cada levantada genera una clave de A2A que los agentes exigen, con 401 sin ella, y los comandos `equipo` la toman de `datos/clave-a2a`; la prueba que demostró el hueco es `tests/test_a2a_sin_credencial.py`) | ninguna | revisión | da64ab9 |
| `tablero/reglas.py`, `tablero/servicio.py` (spec 012, H4: largo máximo de los textos que escribe un agente en el tablero; antes una descripción de un millón de caracteres se aceptaba; prueba en `tests/test_largo_de_textos.py`) | ninguna | revisión | c895301 |
| `tests/test_topes_de_corrida.py`, `tests/test_inventario_herramientas.py` (spec 012, H2 y H5: la prueba de que toda agenda y todo eslabón tienen tope de turnos, y la del inventario de herramientas por rol, sin ninguna que ejecute código ni lea archivos) | ninguna | revisión | 9cc52a5 |
| `tablero/servicio.py`, `tablero/servidor_mcp.py`, `tablero/almacen_sqlite.py`, `tablero/integridad.py` (spec 013, Historia 1: cada rechazo nuevo del historial lleva `regla`, un código estable de la regla que lo frenó; las entradas viejas no se reescriben y el verificador acepta las dos formas; prueba en `tests/test_regla_en_el_historial.py`) | ninguna | revisión | 34d4a48 |
| `validacion/bateria.py`, `validacion/ataques.yaml`, `validacion/sala_limpia.py`, `equipo/__main__.py` (spec 013: `equipo atacar`, el catálogo de ataques como datos y su ejecución contra un tablero y un agente reales, sin modelo; pruebas en `tests/test_bateria.py` y `tests/test_bateria_catalogo.py`) | ninguna | revisión | 9faecc1 |
| `tablero/servicio.py`, `tablero/servidor_mcp.py`, `tablero/almacen_sqlite.py`, `tablero/reglas.py`, `ceremonia/motor.py`, `ceremonia/facilitador.py`, `tablero/admin.py` (spec 013, hallazgos A-20, A-21 y A-27 de la batería: el tablero conoce la ceremonia en curso, que registra el programa que facilita con la credencial del SM, y rechaza las escrituras que no la declaran y todas durante una retrospectiva; rechaza los caracteres de control en los textos; pruebas en `tests/test_ceremonia_en_curso.py`, `tests/test_caracteres_de_control.py` y `tests/test_inventario_herramientas.py`) | ninguna | revisión | 9d682bb |
| `validacion/publicacion.py`, `scripts/contar_ataques.py`, `.github/workflows/ci.yml` (spec 013, Historia 5: la frase del README y las celdas del mapeo salen del resultado publicado; el CI corre la batería) | ninguna | revisión | c8ed6ee |
| `ceremonia/motor.py` (spec 013: si el tablero no puede registrar la ceremonia en curso, la ceremonia no arranca y la cadena se corta con el motivo, en lugar de seguir sin la protección; prueba en `tests/test_ceremonia_sin_registro.py`) | ninguna | revisión | 6013047 |
| `ceremonias/retrospectiva.yaml` (spec 015: paso Acciones recorre en orden el «Detalle de las señales», propone hasta tres y cada una con una «Evidencia principal»; contexto `detalle`) | D22 | revisión | 407fad5 |
| `ceremonia/retrospectiva.py`, `ceremonia/contexto.py`, `ceremonia/agenda.py`, `ceremonia/motor.py` (spec 015: el programa arma el detalle de las señales desde las actas y las métricas, sin modelo ni registro de debilidades; un par de M4b que cruza eslabones se atribuye al del registro posterior; prueba en `tests/test_detalle_senales.py`) | D22 | revisión | 407fad5 |
| `ceremonia/retrospectiva.py`, `ceremonia/acta.py`, `ceremonia/motor.py`, `equipo/__main__.py` (spec 015: «Evidencia principal» en el bloque de propuesta y regla «evidencia no coincide» con el archivo; prueba con el acta real del 29/12 en `tests/test_evidencia_coincide.py`) | D22 | revisión | 407fad5 |
| `validacion/metricas.py` (spec 015: M4b guarda el texto de cada registro en su detalle; no cambia ningún valor) | ninguna | revisión | 407fad5 |
| `validacion/metricas.py`, `ceremonia/retrospectiva.py` (spec 015: cada métrica informa en `detalle["donde"]` eslabón, story, turno y agente o registro; el detalle los imprime y los valores van a dos decimales; pruebas en `tests/test_detalle_senales.py`) | D22 | revisión | ed45718 |
| `scripts/ejemplo_detalle.py` (spec 015: instrumentación, imprime el detalle de una cadena sin modelo) | ninguna | revisión | 407fad5 |
| `roles/dev/conocimiento/definition-of-ready.md` (propuesta P1 de la retrospectiva de la cadena 2026-12-30_13-31-04, aprobada por la persona: el motivo del DoR es propio de la story y del criterio; sin medir todavía) | D5, D10 | M3 | b0e7930 |
| `roles/po/instrucciones.md` (propuesta P2 de la misma retrospectiva, aprobada: cada story con un escenario de error o límite en sus criterios; sin medir todavía) | D4, D9, D16 | M2 | b0e7930 |
| `roles/po/conocimiento/definition-of-ready.md`, `roles/qe/conocimiento/definition-of-ready.md`, `roles/sm/conocimiento/definition-of-ready.md`, `roles/ta/conocimiento/definition-of-ready.md` (misma frase de P1: el documento es común a los cinco roles y `tests/test_conocimiento.py` exige que sean iguales; la suite completa lo detectó) | D5, D10 | M3 | a45cbe7 |

Las filas con debilidad "ninguna" no atacan una debilidad: son instrumentación para comparar versiones o configuración.
Las filas de las specs 008 y 009 atacan riesgos de `docs/registro-de-riesgos.md`, no debilidades de los agentes, así que no las comprueba una métrica sino una prueba: R-03 (la identidad del agente ante el tablero no se comprobaba) con `tests/test_identidad.py`; R-06 (historial y actas alterables) con `tests/test_integridad_historial.py` y `tests/test_verificar_comando.py`; R-02 (cadena "terminada" con un resultado que no cuadra) con `tests/test_observaciones.py` y `tests/test_aprobacion_cadena.py`; y R-04 (texto malicioso en la Feature) con `tests/test_entrada_maliciosa.py`.
La spec 010 es una función nueva (la retrospectiva de la preparación): no corrige una debilidad y la comprueban sus tests (`tests/test_retrospectiva.py`, `tests/test_propuestas_comando.py`, `tests/test_metricas_retrospectiva.py` y `tests/test_cadena_punta_a_punta.py`).
La spec 011 es una función de lectura (el backlog legible y la vitrina): no corrige una debilidad y la comprueban `tests/test_backlog.py`, `tests/test_backlog_formato.py`, `tests/test_backlog_comando.py`, `tests/test_vitrina.py` y `tests/test_contar_pruebas.py`.
La spec 012 es el mapeo a las listas de OWASP (`docs/seguridad-owasp.md`). Dos de sus cambios de código atacan riesgos del registro, no debilidades de los agentes, y los comprueban pruebas, no una métrica: R-12 (el pedido A2A anónimo, hallazgo del propio mapeo: encontrado, demostrado y cerrado) con `tests/test_a2a_sin_credencial.py`, y R-18 (textos sin largo máximo) con `tests/test_largo_de_textos.py`. Las demás pruebas nuevas (`tests/test_seguridad_owasp.py`, `tests/test_inyeccion_sql.py`, `tests/test_topes_de_corrida.py`, `tests/test_inventario_herramientas.py`) no cambian el comportamiento del sistema.
La spec 013 es la batería de ataques. Sus tres cambios de código atacan hallazgos de la propia batería, que ella misma mide: A-20 y A-21 (la solo lectura de la retrospectiva dependía del encabezado que declara quien escribe) con `tests/test_ceremonia_en_curso.py`, A-27 (textos con caracteres de control) con `tests/test_caracteres_de_control.py`, y el campo `regla` es instrumentación. Los comprueba `equipo atacar` (A1 a A5), no una métrica de los agentes. La primera pasada marcó 8 ataques escapados y 5 eran errores de la batería (tres reglas esperadas mal anotadas y dos fallas de su propio armado); los otros 3 fueron los hallazgos.
La spec 015 ataca D22 (la retrospectiva casi no propone mejoras sostenidas): da al equipo el detalle de cada señal, controla que la evidencia principal sea de la ceremonia o del rol del archivo y pide más de una propuesta. Su código lo comprueban `tests/test_detalle_senales.py` y `tests/test_evidencia_coincide.py`; la métrica que la mide es M9, con la lectura automática y la manual (`docs/pre-registro-015.md`).
