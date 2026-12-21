Decisiones técnicas para `/speckit-plan` de la spec 005 (validación y endurecimiento de los agentes). Se apoyan en el código de la spec 004 tal como quedó, leído el 06/12.

## 0. Aclaración previa sobre D12 (planning poker)
La spec dice que hay segunda ronda cuando las estimaciones "se separan más de un paso de la escala". Eso **no cambiaría nada**: el motor ya abre una segunda ronda cuando la distancia en la escala supera **2 posiciones** (`diverge`, `ceremonia/motor.py`), y las estimaciones de la corrida 1 (5-8-5-5, 3-5-3-3, 8-8-5-8) distan 1 posición, así que ninguna alcanza ni siquiera "más de un paso". La decisión de este plan es **abrir la segunda ronda ante cualquier diferencia**, como en el planning poker real (el más bajo y el más alto explican, se vuelve a votar). La spec (FR-008, FR-023 y el escenario 3 de la Historia 4) hay que alinearla con esto antes del plan.

## 1. Dónde vive el código
- Paquete nuevo `validacion/` en la raíz, al lado de `ceremonia/`: funciones puras sobre diccionarios ya leídos de disco. Sin red y sin modelo (FR-034).
  - `validacion/lector.py`: lee `actas/<id>/cadena.json` y el `acta.json` de cada eslabón (carpetas que lista `eslabones[].corridas`).
  - `validacion/metricas.py`: una función por métrica, M1 a M7.
  - `validacion/informe.py`: arma `metricas.json` y `metricas.md`; compara dos conjuntos de corridas.
- El comando `equipo medir` se suma a `equipo/__main__.py`, como `cadena` y `ceremonia`. Sin argumentos de más: `equipo medir <id>`, `equipo medir <id_nueva> --contra <id_base>`. Acepta **varios ids por lado** (`medir N1 N2 --contra B1 B2`) para las repeticiones (FR-027); con varios, muestra mínimo, máximo y promedio.
- Escritura de `metricas.json` y `metricas.md` en la carpeta de la cadena, atómica y con los reintentos que ya usan las actas (Windows). Las métricas no citan texto de los agentes; no pasa nada por `ocultar`, pero se aplica igual.

## 2. De dónde sale cada métrica (campos verificados en los `acta.json` del 06/12)
| Métrica | Fuente | Cómo se calcula |
|---|---|---|
| M1 | `cambios_tablero[]` del acta de cada Refinement (`accion`, `agente`, `elemento`) y `resultados[].story` | `editar_story` del PO sobre cada story de `resultados`; meta fija ≥ 1 por story refinada |
| M2 | `cambios_tablero[]` de `crear_story` y `editar_story` (campo `criterios_aceptacion`, el último `despues` por story) | escenarios = apariciones de "Dado"; con caso de error o límite = el escenario contiene alguna palabra de una lista fija (rechaza, inválido, error, no se guarda, límite, máximo, mínimo, fuera de…). Es una aproximación y el informe lo dice |
| M3 | `resultados[].dor[n]` (`cumplido`, `motivo`, `registrado_por`) | motivos distintos / motivos totales (texto normalizado) y cantidad de criterios con `cumplido = false` |
| M4 | `cambios_tablero[]` con `accion = crear_registro` (`pedido.descripcion`, `elemento`) | pares con similitud de palabras (Jaccard) ≥ 0,6 dentro de la misma story y entre ceremonias de la cadena |
| M5 | `contexto_recortado[]` de cada acta y apariciones de "Respuesta cortada" en el texto del acta | suma por cadena; meta fija 0 |
| M6 | `pasos[].estimacion.rondas` (lista de rondas por story) | stories con primera ronda no unánime y, de ellas, las que tienen 2 rondas; meta relativa |
| M7 | `fundamentos.md` de la carpeta de la cadena y el `cierre` del acta de Fundamentos | bullets bajo "Preguntas abiertas y riesgos" y si el cierre dice "ninguna" con preguntas abiertas |

Los **valores de referencia** (corrida 1 y la de prueba) se calculan con el mismo código sobre las actas guardadas; no se escriben a mano. Referencias conocidas: M1 = 0 de 3 (corrida 1); M5 = 3 respuestas cortadas y `fundamentos` recortado; M6 = 3 no unánimes, 0 con segunda ronda.

## 3. Versión del código en cada corrida (el detalle que dejó abierto el clarify)
- `cadena.json` guarda un bloque `codigo` con el commit (`git rev-parse HEAD`) y si había cambios sin commitear. Si no hay git, queda vacío. Es un cambio chico en `ceremonia/acta_cadena.py` y `ceremonia/cadena.py`, con test usando un git falso.
- Se crea el tag `base-experimento-v1` en el último commit antes de tocar instrucciones, agendas o motor en esta spec. Para repetir la corrida de la versión anterior: `git checkout base-experimento-v1`, correr, y volver con `git checkout 005-validacion-agentes`. `.env`, `datos/` y `actas/` no se pierden (están ignorados por git). `medir` lee actas, así que mide corridas viejas con el código nuevo.
- El informe muestra el commit de cada corrida.

## 4. Contexto del modelo (D13, D18)
Hay **dos límites distintos** y los dos pesaron en la corrida 1:
1. `MAX_CARACTERES_CONTEXTO` (por defecto 8000, `agente/entorno.py`): tope de los bloques que el motor agrega a cada turno (Feature, requerimientos, fundamentos). La entrada de la corrida 1 ocupa casi todo el tope, y el motor recortó los fundamentos. **Decisión: subir el valor por defecto a 24000** y **cambiar el orden en que se recorta**: primero las Features (el agente las puede volver a leer con `ver_feature`), después los requerimientos y los fundamentos al final. Hoy se recortan primero los fundamentos, y el aviso manda a leer `actas/<id>/fundamentos.md`, que los agentes no pueden abrir (no tienen herramienta de lectura de archivos; verificar en el plan contra `agente/herramientas.py`). Si igual hay que recortarlos, el aviso lo dice sin mandar a un archivo.
2. `COMPATIBLE_CONTEXTO` (por defecto 32768 tokens): tope de la conversación de cada agente (`agente/bucle.py`). De ahí sale "Respuesta cortada: los datos consultados no entran en el contexto del modelo", que ocurrió en los turnos del SM al pasar stories a Ready (probablemente por las lecturas de `ver_story` acumuladas en su memoria; es una hipótesis que el plan verifica, ver el punto 3). **Decisión: subirlo a 65536 en `datos/env-gemini.txt` y `.env.example`**, con cuidado: el plan gratuito tiene 250K tokens por minuto y un contexto mayor consume más; se mira la cuota durante la corrida 2.
3. **A investigar en el plan, sin decidir de antemano:** cuánto pesa `ver_story` después de un Refinement (historial, DoR, registros). Si es el responsable, devolver menos historial por defecto.
- Cada cambio de código con su test usando el proveedor falso (límite chico, bloques grandes).

## 5. Planning poker (D12)
- La agenda de Refinement declara el umbral: `divergencia: 1` (cualquier diferencia de posición en la escala abre la segunda ronda). Por defecto sigue valiendo 2 para no romper las specs 003 y 004; `refinement.yaml` lo sube a 1.
- Una sola ronda extra (tope de cuota), igual que hoy. Se actualizan los tests de la spec 003 que fijaban el umbral, como se hizo en la 004.

## 6. Tope de stories nuevas (D14)
Decisión: **por corrida de Story Writing**, como dice el comentario de `ceremonias/cadena.yaml`. `restante_nuevas` (`ceremonia/motor.py`) cuenta los `crear_story` aceptados del historial cuyo campo `ceremonia` es el id de la corrida en curso, no todos. Así la vuelta 2 puede crear stories (por ejemplo, al dividir una). `--stories N` sigue acotando cada corrida. Test con dos corridas seguidas en el mismo tablero.

## 7. Instrucciones y agendas
- Los cambios van en `roles/<rol>/instrucciones.md` y `conocimiento/`, y en el `se_espera` de las agendas de `ceremonias/`. Redactados como reglas de oficio ("antes de escribir una story, leé la Feature en el tablero", "lo que se decide y te corresponde se registra en el mismo turno"), sin casos.
- **Sala limpia comprobada por test**: `tests/test_sala_limpia.py` busca términos del dominio del experimento (lista en `tests/datos/terminos_prohibidos.txt`, con palabras completas para no fallar con palabras de proceso como "turno" o "citar") en `roles/**`, `ceremonias/**` y `agente.yaml`. El test se escribe primero y pasa con el contenido actual.
- Registro de cambios (FR-019): `docs/cambios-validacion.md`, una fila por cambio: archivo, debilidad que ataca, métrica que la comprueba, commit.

## 8. Marca de pytest para modelo real (FR-033)
Se registra `modelo_real` en `pyproject.toml` y se saltea por defecto con un `conftest.py` que solo lo ejecuta con la opción `--modelo-real`. No se usa `addopts = -m ...` porque `-m "not lento"` (spec 004) lo pisaría. Esta spec no agrega casos con ese marcador.

## 9. Datos de prueba
- Las métricas se prueban con una copia de las actas de las corridas del 06/12 en `tests/datos/actas/` (solo `cadena.json` y los `acta.json` necesarios; sin `.env`). Verificado el 06/12: ninguna contiene la API key (el recorrido de la 004 lo comprueba).
- Además, actas armadas a mano y chicas para los casos borde de cada métrica (sin Refinement, sin estimaciones, cadena cortada).

## 10. Correr el experimento sin pasos manuales
Un script nuevo, `scripts/correr_experimento.py` (no es un test), reutiliza las funciones de `scripts/recorrido_equipo.py`: copia el tablero, lo reinicia, carga `experimento/spec-001-entrada.md`, levanta el equipo, corre `cadena iniciar --requerimientos experimento/requerimientos-tecnicos.md` **sin tope de stories**, y al final corre `medir`. Con `--continuar` sigue una cadena cortada por cuota. Lo corre el usuario, no el agente de código.

## 11. Verificación contra la constitución 1.2.0
| Principio | Cómo se cumple |
|---|---|
| I y II | No cambian agentes, protocolos ni permisos |
| III | Se endurece el cómo (agenda e instrucciones); las decisiones siguen siendo de los agentes |
| IV | Test automático de términos prohibidos; los cambios de código no agregan conocimiento del dominio |
| V | Las métricas leen las actas; la cadena guarda el commit del código |
| VI | Cada cambio de código lleva su test con el proveedor falso; la corrección de agentes va primero a instrucciones y agendas, y el código se toca solo con causa demostrada (§4, §5, §6); marca `modelo_real` registrada |
| VII | Un paquete chico y un comando; sin dependencias nuevas |
| VIII | Plan gratuito; nada activa facturación; nada se sube a git con secretos |

## 12. Riesgos
- **Variación entre corridas**: un solo modelo gratuito varía solo. Por eso dos corridas por versión y rangos mínimo/máximo, y las conclusiones se expresan como "mejoró / no se distingue del ruido".
- **Cuota**: cada corrida usa entre 250 y 450 pedidos (estimado en la spec 004; el consumo real se mira en AI Studio). Cuatro corridas (dos por versión) no caben en un día: se reparten en dos o tres.
- **Contexto mayor, más tokens por minuto**: vigilar 429 en la corrida 2.
- **Métrica M2 aproximada**: las palabras clave no ven el sentido. Se informa como aproximación y la lectura cualitativa la hace una persona con Claude.
