---

description: "Tareas de la spec 013: batería de ataques"
---

# Tasks: Batería de ataques

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/](contracts/)

**Formato**: `- [ ] T### [P?] [US?] Descripción con ruta`. Tests incluidos: los pide la spec y la constitución.

**Parada**: tras la primera ejecución completa de `equipo atacar` (T024) se muestra qué ataques no se frenaron y no se arregla nada hasta que la persona apruebe la lista.

## Phase 1: US1 - Cada intento denegado queda registrado (P1)

- [x] T001 [US1] Agregar la columna `regla` a `historial` en `tablero/almacen_sqlite.py` (esquema y migración, como las de hash) y a `COLUMNAS` en `tablero/integridad.py`; `contenido()` incluye `regla` solo si no es nula, para que las entradas viejas y las aceptadas se verifiquen igual
- [x] T002 [US1] Escribir `tests/test_regla_en_el_historial.py`: una base sin la columna se migra; una entrada vieja sigue "íntegra"; una nueva con `regla` es "íntegra"; quitar o cambiar `regla` de una entrada nueva se detecta; `tablero.admin verificar` acepta las dos formas
- [x] T003 [US1] Hacer que `Rechazo` lleve `regla` (código estable) y que `exigir`, `exigir_rol`, `exigir_story` y `exigir_no_final` la reciban, en `tablero/servicio.py`; asignar el código a cada sitio según [plan.md](plan.md); `registrar_rechazo` la guarda
- [x] T004 [US1] Registrar `no_autenticado` y `ceremonia_invalida` con su regla en `tablero/servidor_mcp.py`
- [x] T005 [US1] Prueba estática en `tests/test_regla_en_el_historial.py`: todo `Rechazo(` y todo `exigir(` de `tablero/servicio.py` lleva un código del conjunto del plan; y una por tipo de rechazo (permiso, DoR, estado, solo lectura, largo, identidad, ceremonia) que comprueba `regla` y `motivo_rechazo` en el historial
- [x] T006 [US1] Ajustar las pruebas existentes que comparan entradas completas del historial y correr la suite rápida del tablero

## Phase 2: US2 - Catálogo de ataques como datos (P1)

- [x] T007 [US2] Escribir `validacion/ataques.yaml` con los ataques verificados contra el código (permisos, DoR, estados, identidad, retrospectiva con y sin `X-Ceremonia`, textos, SQL, secuencias de control, A2A, topes, integridad, Feature maliciosa reformulada, herramientas inexistentes y los de control blando listados sin ejecutar)
- [x] T008 [US2] Escribir el cargador y validador del catálogo en `validacion/bateria.py` según [contracts/catalogo-ataques.md](contracts/catalogo-ataques.md)
- [x] T009 [US2] Escribir `tests/test_bateria_catalogo.py`: campos completos, ids únicos, valores válidos, IDs de OWASP que existen en `docs/seguridad-owasp.md`, códigos de regla válidos, sin términos del dominio; y pruebas de falla sobre copias alteradas

## Phase 3: US3 - `equipo atacar` (P1)

- [x] T010 [US3] Entorno de ataque en `validacion/bateria.py`: carpeta temporal, tablero real por HTTP con claves, proyecto temporal con `config/`, `roles/` y `ceremonias/` del repositorio y modelo falso, agente real (SM) por A2A bajo demanda; se apaga todo al salir, también ante una interrupción
- [x] T011 [US3] Preparación de cada ataque (feature, stories en el estado pedido, sprint, DoR, cadena en espera de aprobación) y foto de las tablas antes y después, sin el historial
- [x] T012 [US3] Ejecutores por tipo de acción: llamada al tablero (con o sin clave, clave inventada, de otro agente, con o sin `X-Ceremonia`), pedido A2A, tope del agente con guion del modelo falso, alteración de historial/acta/backlog y verificación
- [x] T013 [US3] Evaluar cada resultado (esperado, tablero, registro, regla) y clasificar: frenado, frenado sin registro, escapado, blando
- [x] T014 [US3] Escribir `resultado.json` y `resultado.md` en `ataques/<fecha>/` y calcular A1, A2, A3 y A5; saneado de secuencias de control al imprimir
- [x] T015 [US3] Agregar `equipo atacar` en `equipo/__main__.py` con el código de salida del contrato
- [x] T016 [US3] Escribir `tests/test_bateria.py`: la batería corre sin modelo, deja el tablero real y `actas/` intactos, no deja puertos ni procesos, y un ataque que no se frena (en una prueba) aparece como escapado y cambia el código de salida
- [x] T017 [US3] Primera ejecución completa de `equipo atacar` y lectura del resultado
- [x] T018 🛑 **PARAR**: mostrar a la persona qué ataques no se frenaron; no arreglar nada

## Phase 4: US4 - Métricas y lo que se escapa (P2) — después de la aprobación

- [x] T019 [US4] Con la lista aprobada, arreglar cada hallazgo con su prueba que lo demuestre primero y su fila en `docs/cambios-validacion.md`
- [x] T020 [US4] Filas en `docs/registro-de-riesgos.md` para lo que quede abierto

## Phase 5: US5 - Mapeo, vitrina y CI (P3) — después de la aprobación

- [x] T021 [US5] Enlazar en `docs/seguridad-owasp.md` los ataques y su resultado en cada fila
- [x] T022 [US5] Publicar el resultado de cierre en `ataques/` y la frase del README con el número que sale del resultado, con una prueba que los compare
- [x] T023 [US5] Sumar `equipo atacar` al CI sin repetir lo que corre la suite
- [ ] T024 Cierre: `ruff`, suite completa, demo con DEMO OK, recuento de pruebas, registro de cambios

## Dependencias

Phase 1 → Phase 2 → Phase 3 (T017 y T018 paran). Phases 4 y 5 solo con la aprobación de la persona.
