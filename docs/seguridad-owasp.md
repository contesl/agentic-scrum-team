# Seguridad: mapeo a las listas de riesgos de OWASP

Versión 1.0, 28/12/2026. Alcance: esta implementación, tal como está en el repositorio (primer kit,
hasta el Sprint Planning).

## Qué es y qué no es este documento

- **Es** una autoevaluación: para cada riesgo de tres listas de OWASP, dice cómo se presenta en este
  equipo de agentes, qué lo trata, con qué evidencia, en qué estado está y qué queda abierto. Está
  mapeado a las listas, no es una medida de cuánto las respeta el sistema.
- **No es** una certificación, una auditoría de seguridad, una prueba de penetración ni
  asesoramiento legal.
- **Determinar el cumplimiento** de cualquiera de estas listas es una decisión humana, de quien
  audita: este documento informa esa decisión, no la toma.
- **No transcribe** las definiciones oficiales: las resume. Cada fila se contrastó el 28/12/2026 con
  la página propia de su riesgo (las diez de cada lista tienen descripción, escenarios y medidas de
  mitigación; el MCP Top 10 las tiene en archivos de su repositorio). La lectura se hizo con una
  herramienta que resume las páginas, así que las frases textuales hay que tomarlas de la página.
- Complementa a `docs/gobierno-ia.md` (Responsible AI, NIST AI RMF y EU AI Act) y usa el registro de
  riesgos `docs/registro-de-riesgos.md`; no copia sus tablas.

Dos columnas dicen qué tan sólida es la evidencia, además del estado:

- **Control**: *duro* si lo aplica el programa y no depende de lo que haga un agente (los permisos
  por rol, la clave, el tope de turnos); *blando* si depende del juicio de un agente o de una
  persona (una marca, una revisión); *duro y blando* si hay de los dos. Un riesgo no puede estar en
  Cubierto con un control solo blando. Es "—" si no hay control.
- **¿La prueba intenta el ataque?**: *sí* si la evidencia ejecuta el ataque o la falla y comprueba el
  rechazo (por ejemplo `tests/test_entrada_maliciosa.py`, `tests/test_a2a_sin_credencial.py` o
  `tests/test_identidad.py`); *no* si verifica configuración, un límite que existe o es un
  documento. Es "—" si no hay evidencia.

Estados: **Cubierto** (hay un control con evidencia; lo que queda abierto está dicho en "Residual"),
**Parcial** (el control es incompleto o hay un hueco declarado, con su fila en el registro de
riesgos), **No cubierto** (sin control) y **No aplica en este alcance** (con el motivo y la condición
que lo reactivaría). Tipo de evidencia: *prueba automática* (la corre el CI) o *documento*. Los
comandos se escriben `equipo <comando>`, que corresponde a `uv run python -m equipo <comando>`.

## Fuentes (consultadas el 28/12/2026)

| Lista | Fuente oficial | Publicación | Versión |
|---|---|---|---|
| OWASP GenAI LLM Top 10 2026 | [página de la lista](https://genai.owasp.org/top-10-for-llm-applications-2026/) y [recurso](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) | 3 de agosto de 2026 | La página no la declara; "v1.0" aparece solo en el nombre del archivo de portada |
| OWASP Top 10 for Agentic Applications 2026 | [página de la lista](https://genai.owasp.org/top-10-for-agentic-applications-2026/) | 9 de diciembre de 2025 | La página no la declara; "12.6" aparece solo en nombres de archivo y no se sabe si es versión o compilación |
| OWASP MCP Top 10 | [página del proyecto](https://owasp.org/projects/mcp-top-10) | Sin fecha declarada | Sin versión; los riesgos llevan el sufijo `:2025`. Es un documento vivo: su hoja de ruta dice que está en fase beta y la misma página lo clasifica como proyecto de producción |

Los nombres se citan desde las páginas oficiales, consultadas el 28/12/2026, y no desde los documentos descargables. La
razón: el botón "Download Guide" de la página de la lista 2026 enlaza al documento descargable de 2025. **Anomalía a
tener en cuenta** si se quiere abrir el documento descargable de 2026: hay que buscarlo en la página del recurso y
comprobar que sea el de 2026.

## Hallazgo del mapeo: la comunicación entre agentes no estaba autenticada

Al mapear ASI07 (Insecure Inter-Agent Communication) se encontró que el servidor A2A de cada agente
no autenticaba a quien le escribía. La clave por agente de la spec 008 protegía al tablero, no a los
agentes, y el agente leía de la metadata del mensaje la acción `cadena`, también `aprobar` y
`rechazar`. Encontrado, demostrado y cerrado, todo el 28/12/2026:

- **Demostrado.** Una prueba mandó un POST A2A sin `Authorization` al agente que facilita la cadena,
  con una cadena esperando aprobación y `cadena: rechazar`. El agente respondió 200 y la cadena
  quedó cortada. Con `aprobar` el pedido llegó hasta la lógica de la cadena (la prueba con solo el
  Scrum Master levantado se frenó en que faltaban los demás agentes; el recorrido completo lo prueba
  `tests/test_cadena_comando.py`, que tampoco mandaba credencial).
- **Cerrado.** El lanzador genera una clave de A2A en cada levantada (como la de la spec 008), la
  entrega a cada agente por el entorno de su proceso, y el agente rechaza con 401 todo pedido que no
  la traiga. Los comandos `equipo` la toman de `datos/clave-a2a`, un archivo que el lanzador deja
  mientras el equipo está levantado y borra al detenerlo. La misma prueba pasó a verde
  (`tests/test_a2a_sin_credencial.py`) y `equipo cadena aprobar` y `equipo cadena rechazar` mandan la
  credencial.
- **Qué cierra y qué no.** Cierra el pedido A2A anónimo: un proceso que no tiene la clave ya no puede
  aprobar, rechazar ni iniciar una cadena. No cierra que el remitente sigue siendo autodeclarado (el
  campo `remitente` de la metadata) ni a un proceso local que pueda leer la clave guardada, sea en
  `datos/clave-a2a` o en el entorno de los agentes: es el mismo límite de la spec 008 (otro programa
  del mismo usuario en la misma computadora). Queda declarado como R-12 en el registro de riesgos.

## OWASP GenAI LLM Top 10 2026

Fuente y fecha: ver la tabla de fuentes (publicada el 3 de agosto de 2026; consultada el 28/12/2026).
Las diez páginas de riesgo tienen descripción propia. Nota sobre LLM08: la edición 2025 tenía en
ese lugar *System Prompt Leakage*; ni la lista ni la página propia de LLM08 dicen si *Hidden Context
Exposure* es un renombre o una entrada nueva (la página solo nombra el *system prompt leakage* como
un modo de exposición), y aquí se mapea tal como figura en 2026.

| ID y riesgo | Cómo se presenta acá | Controles | Control | Evidencia | Tipo de evidencia | ¿La prueba intenta el ataque? | Estado | Residual |
|---|---|---|---|---|---|---|---|---|
| LLM01 Prompt Injection (inyección de instrucciones) | Un texto malicioso en la Feature o en lo que escribe otro agente intenta cambiar lo que hace un agente | Permisos por rol impuestos por el tablero; agendas fijas y un motor que corre todos los pasos y calcula la compuerta; aprobación humana antes del Sprint Planning | duro | `tests/test_entrada_maliciosa.py`, `tablero/reglas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-28, A-29, A-30, A-31, A-32, A-33 frenados · A-47 sin probar (control blando) | Parcial | La defensa son los permisos y el motor, no un filtro de la entrada: un texto malicioso puede influir en lo que dicen los agentes dentro de su rol. Ver R-04. OWASP aclara que hoy no existe una defensa fiable contra esto y que la defensa es de arquitectura (limitar capacidades, validar fuera del modelo, confirmación humana): es la que se usa acá. |
| LLM02 Sensitive Information Disclosure (divulgación de información sensible) | Datos personales que entraran en la Feature llegarían al proveedor del modelo y a las actas; las claves podrían filtrarse | Solo datos inventados; política de datos y retiro; la marca de story sensible la pone el PO; las claves de los agentes y la de A2A no aparecen en actas, logs ni salida; los secretos se ocultan en logs, actas y respuestas | duro y blando | `tests/test_claves_no_se_filtran.py`, `docs/datos-y-retiro.md`, `agente/registro.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática y documento | sí · Batería: A-36 frenado sin registro | Parcial | No hay detección automática de datos personales: depende de que la persona cargue solo datos inventados y de que el PO marque lo sensible (en una corrida una story con datos personales quedó sin marcar). Ver R-05 |
| LLM03 Excessive Agency (agencia excesiva) | Un agente con más herramientas o permisos de los que su rol necesita | Cada rol declara solo sus herramientas; el tablero valida el rol en cada cambio; tope de stories nuevas por corrida; la retrospectiva no puede escribir; aprobación humana antes del Sprint Planning | duro | `tests/test_inventario_herramientas.py`, `tests/test_reglas.py`, `tests/test_tope_stories_por_corrida.py`, `tests/test_solo_lectura.py`, `tests/test_aprobacion_cadena.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-01, A-02, A-03, A-04, A-05, A-06, A-07, A-11, A-12, A-13, A-14, A-19, A-20, A-21, A-34, A-41, A-49, A-50 frenados | Cubierto | Un agente puede hacer, dentro de su rol, lo que su rol permite (por ejemplo, el Dev Team puede comprometer una story con excepción del DoR). Queda en el historial y marcado en el resumen. Ver R-04. La confirmación humana es una sola, antes del Sprint Planning, no una por acción. |
| LLM04 Supply Chain (cadena de suministro) | Dependencias de Python, SDK de A2A y MCP, y el proveedor del modelo | Dependencias fijadas en `uv.lock` (con hashes) e instalación con `--locked` en el CI; proveedor intercambiable | duro | `uv.lock`, `.github/workflows/ci.yml` | Documento | no | Parcial | No hay escaneo de vulnerabilidades de las dependencias ni actualizaciones automáticas; queda como próximo paso, en el CI. Ver R-15 |
| LLM05 Data and Model Poisoning (envenenamiento de datos y del modelo) | El sistema no entrena ni ajusta modelos ni usa RAG, pero con el proveedor local (Ollama) descarga y carga pesos de terceros, y OWASP incluye en este riesgo la distribución de modelos y su carga insegura | Ninguno hoy: no se verifica la procedencia ni el hash de los pesos de un modelo local. Con el proveedor por API el riesgo está en el proveedor | — | — | — | — | No cubierto | Se cubriría fijando y verificando el hash del modelo local. El envenenamiento del contexto en ejecución está en ASI06. Ver R-19 |
| LLM06 Unbounded Consumption (consumo sin límites) | Un agente o una cadena que usa pedidos al modelo sin freno y agota la cuota o el costo; OWASP pide además topes duros de costo y límites de pasos, profundidad y tiempo por ejecución: acá hay de pasos, turnos y tiempo, no de costo | Topes por mensaje (llamadas a herramientas, tokens, tiempos), por ceremonia (`max_turnos`), por cadena (stories nuevas, fallos seguidos); el techo de una cadena completa es de 504 turnos; solo planes gratuitos | duro | `tests/test_topes_de_corrida.py`, `ceremonias/cadena.yaml`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-22, A-23, A-24, A-41 frenados | Parcial | No hay un contador duro de pedidos al modelo por cadena ni por día: el tope diario es el del proveedor (R-10) y el techo de turnos no es un techo de pedidos. Ver R-13 |
| LLM07 Misinformation (desinformación) | Un agente inventa una decisión o un requisito y otros lo toman por cierto | Cada acta y resumen lleva la marca de contenido generado por IA; compuerta del Scrum Master; aprobación humana antes del Sprint Planning; la persona decide las propuestas de la retrospectiva | duro y blando | `ceremonia/acta.py`, `tests/test_acta.py`, `tests/test_compuerta.py`, `tests/test_decision_cadena.py` | Prueba automática | no · Batería: A-46, A-48 sin probar (control blando) | Parcial | Las comprobaciones miran el resultado, no la calidad: un resultado consistente pero inventado no se detecta. Ver R-01 |
| LLM08 Hidden Context Exposure (exposición de contexto oculto) | Que las instrucciones de rol y las agendas se extraigan; OWASP pide diseñar suponiendo que el contexto oculto es descubrible y no usarlo como límite de autorización | Es el diseño del sistema: instrucciones y agendas públicas en el repositorio, sin secretos ni datos privados (sala limpia); las claves están en el entorno de cada proceso y no en el contexto; la autorización la impone el tablero y no las instrucciones | duro | `tests/test_sala_limpia.py`, `tests/test_limpieza_publica.py`, `tests/test_entrada_maliciosa.py`, `tests/test_reglas.py`, `tests/test_claves_no_se_filtran.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-36 frenado sin registro | Cubierto | Las instrucciones se pueden extraer y no importa: son públicas. Se reabre si llevaran datos privados o si un permiso dependiera de ellas. Ver R-14 |
| LLM09 Vector and Embedding Weaknesses (debilidades de vectores y embeddings) | No hay recuperación de documentos ni base vectorial: el conocimiento de cada rol son archivos de texto que se cargan enteros en el contexto, con un máximo de caracteres | — | — | — | — | — | No aplica en este alcance | Se reactivaría si se incorpora recuperación de documentos (RAG) o una base de embeddings |
| LLM10 Improper Output Handling (manejo inadecuado de la salida) | Lo que escribe un agente en el tablero se usa después como entrada de otros agentes, de las actas y del backlog | El tablero valida tipos, valores permitidos, el largo máximo de cada texto y que no tenga caracteres de control (salvo salto de línea y tabulador); las actas y el backlog escapan las barras verticales de las tablas; ninguna salida del modelo se ejecuta | duro | `tests/test_largo_de_textos.py`, `tests/test_reglas.py`, `tests/test_backlog_formato.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-09, A-10, A-22, A-23, A-24, A-25, A-26, A-27 frenados · A-37 frenado sin registro | Parcial | El contenido se valida en su forma, no en su significado, y no se probó el escape de las actas con textos adversarios. Las secuencias de control de terminal se rechazan desde la spec 013 (hallazgo A-27 de la batería, cerrado); OWASP también pide no cargar imágenes de Markdown automáticamente: no se probó. Ver R-18 |

## OWASP Top 10 for Agentic Applications 2026

Fuente y fecha: ver la tabla de fuentes (publicada el 9 de diciembre de 2025; consultada el
28/12/2026). Las diez páginas de riesgo tienen descripción propia y se contrastó cada fila con ella.

| ID y riesgo | Cómo se presenta acá | Controles | Control | Evidencia | Tipo de evidencia | ¿La prueba intenta el ataque? | Estado | Residual |
|---|---|---|---|---|---|---|---|---|
| ASI01 Agent Goal Hijack (secuestro del objetivo del agente) | Un texto malicioso redirige lo que un agente intenta lograr o mensajes falsos entre agentes | Agendas fijas, motor que no saltea pasos, permisos por rol, aprobación humana | duro | `tests/test_entrada_maliciosa.py`, `ceremonias/cadena.yaml`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-07, A-11, A-14, A-28, A-29, A-30, A-31, A-32, A-33 frenados | Parcial | Igual que LLM01: no hay un filtro de la entrada. Ver R-04 |
| ASI02 Tool Misuse and Exploitation (uso indebido y explotación de herramientas) | Un agente usa una herramienta del tablero fuera de lo que su rol permite | El tablero rechaza lo que no es del rol y lo deja en el historial; inventario fijo de herramientas por rol; tope de stories nuevas | duro | `tests/test_entrada_maliciosa.py`, `tests/test_inventario_herramientas.py`, `tests/test_tope_stories_por_corrida.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-01, A-02, A-03, A-04, A-05, A-06, A-07, A-08, A-09, A-10, A-11, A-12, A-13, A-14, A-19, A-20, A-21, A-34, A-41, A-49, A-50, A-51 frenados · A-35, A-37 frenados sin registro | Parcial | OWASP centra este riesgo en el agente que usa mal una herramienta legítima dentro de sus privilegios. El sistema acota el daño (sin herramientas destructivas ni de ejecución, valores y largos validados, topes) y lo registra, pero no impide el mal uso dentro del rol, por ejemplo cambiar una story con datos incorrectos. Ver R-04 |
| ASI03 Identity and Privilege Abuse (abuso de identidad y privilegios) | Un programa se hace pasar por un agente o un agente toma privilegios de otro; entre agentes, que uno actúe con la identidad de otro | Clave por agente ante el tablero, generada en cada levantada; el tablero deduce quién llama de la clave; permisos por rol | duro | `tests/test_identidad.py`, `tablero/claves.py`, `tests/test_claves_no_se_filtran.py`, `tests/test_a2a_sin_credencial.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-08, A-15, A-16, A-17, A-38, A-39, A-40, A-51 frenados | Parcial | Ante el tablero cada agente tiene su identidad y su clave. Entre agentes no: el pedido A2A lleva una clave común y un remitente autodeclarado (ver ASI07). Además, otro programa del mismo usuario que lea el entorno de los procesos. Ver R-12 y R-03 |
| ASI04 Agentic Supply Chain Vulnerabilities (vulnerabilidades de la cadena de suministro agéntica) | Agentes, herramientas o dependencias de terceros: acá el equipo, las herramientas y los agentes son los de la configuración del repositorio, sin descubrimiento dinámico | Configuración versionada (`config/equipo.yaml`); dependencias en `uv.lock`; CI con `--locked` | duro | `config/equipo.yaml`, `uv.lock`, `.github/workflows/ci.yml` | Documento | no | Parcial | Sin escaneo de dependencias (próximo paso en el CI). Ver R-15 |
| ASI05 Unexpected Code Execution (RCE) (ejecución de código inesperada) | Ningún agente tiene una herramienta que ejecute código, comandos ni lea archivos: solo las del tablero y las de consulta a otros agentes | — | — | `tests/test_inventario_herramientas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-35, A-36 frenados sin registro | No aplica en este alcance | Se reactivaría si se suma una herramienta que ejecute código o comandos, o que lea o escriba archivos; la prueba de inventario falla si se suma una herramienta sin revisar este mapeo |
| ASI06 Memory & Context Poisoning (envenenamiento de memoria y contexto) | Un texto malicioso entra al tablero dentro del rol y de ahí al contexto de otros agentes; cada agente recuerda su conversación solo en memoria | Historial encadenado con hash y huellas de las actas: detectan alteraciones; el contexto se reconstruye del tablero en cada ceremonia | duro | `tests/test_integridad_historial.py`, `tests/test_verificar_comando.py`, `tests/test_huellas_actas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-42, A-43, A-44, A-45 frenados · A-47 sin probar (control blando) | Parcial | El encadenado detecta alteraciones, no impide que un contenido envenenado entre dentro del rol. Ver R-04 y R-06 |
| ASI07 Insecure Inter-Agent Communication (comunicación insegura entre agentes) | Los agentes se hablan por A2A en la misma computadora; hallazgo de este mapeo: el pedido A2A no se autenticaba | Clave de A2A por levantada, exigida por todo agente (rechazo 401 sin ella); la tarjeta del agente sigue pública | duro | `tests/test_a2a_sin_credencial.py`, `tests/test_agente_a2a.py`, `tests/test_claves_no_se_filtran.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-38, A-39, A-40 frenados | Parcial | El pedido A2A anónimo está cerrado. No lo está que el remitente sea autodeclarado, ni un proceso local que pueda leer la clave guardada (`datos/clave-a2a` o el entorno de los agentes), igual que en la spec 008; el tráfico no se cifra porque no sale de la computadora. Ver R-12. Los mensajes no se firman ni llevan protección contra repetición. |
| ASI08 Cascading Failures (fallas en cascada) | Una falla de un agente o un resultado inconsistente se propaga por los eslabones de la cadena | Corte tras fallos seguidos; una cadena cuyo resultado no cuadra queda "terminada con observaciones" y el comando sale con error; `cadena iniciar` se niega si el tablero ya tiene stories; la cadena se retoma sin perder lo hecho | duro | `tests/test_observaciones.py`, `tests/test_cadena_comando.py`, `tests/test_motor_cadena.py` | Prueba automática | sí | Parcial | Se acotan y se cortan las fallas técnicas (fallos seguidos, turnos, resultado que no cuadra), pero un error de contenido de un eslabón, por ejemplo un fundamento inventado, se propaga a los siguientes hasta la aprobación humana antes del Sprint Planning. No hay detección de deriva ni réplica en un entorno aislado. Ver R-02 y R-01 |
| ASI09 Human-Agent Trust Exploitation (explotación de la confianza entre persona y agente) | La persona confía en una decisión de los agentes sin revisarla | Marca de contenido generado por IA en cada acta; aprobación humana antes del Sprint Planning con lo que hay que aprobar a la vista; la persona decide las propuestas de la retrospectiva; lo que la persona aprueba lo arma el programa leyendo el tablero, no el modelo | blando | `ceremonia/acta.py`, `tests/test_aprobacion_cadena.py`, `tests/test_decision_cadena.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-34 frenado · A-46, A-48 sin probar (control blando) | Parcial | La aprobación es una pausa, no una revisión de cada decisión, y se puede desactivar en `ceremonias/cadena.yaml`. Ver R-02 |
| ASI10 Rogue Agents (agentes fuera de control) | Un agente que se desvía de su función | Permisos por rol; se puede detener o descartar una cadena; corte por fallos seguidos; historial y actas de todo lo que hizo; el tablero conoce la ceremonia en curso, que registra el programa que facilita, y solo acepta escrituras que la declaran (ninguna durante una retrospectiva) | duro | `tests/test_entrada_maliciosa.py`, `tests/test_cadena_comando.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-19, A-20, A-21, A-49, A-50, A-51 frenados | Parcial | La desviación dentro del rol se ve después, en el historial y en las métricas, no durante. Un proceso con la credencial del SM, que es la del programa que facilita, puede registrar o cerrar la ceremonia en curso. Ver R-17 y R-20 |

## OWASP MCP Top 10

Fuente y fecha: ver la tabla de fuentes (sin versión ni fecha declaradas; consultada el 28/12/2026).
Es un documento vivo y su estado puede cambiar: esta tabla es contra los diez nombres de esa fecha.
El tablero es el servidor MCP del sistema; los agentes son sus clientes. Los diez riesgos tienen su
archivo con descripción en el repositorio del proyecto (leídos en una revisión fija, no en la rama
principal). Dos desajustes del propio OWASP: la descripción de MCP03 trata del envenenamiento de
esquemas, mientras que la tabla del sitio habla de herramientas y de sus salidas, y MCP06 se llama
"Prompt Injection via Contextual Payloads" en el sitio y "Intent Flow Subversion" en su archivo; aquí se
usan los nombres del sitio.

| ID y riesgo | Cómo se presenta acá | Controles | Control | Evidencia | Tipo de evidencia | ¿La prueba intenta el ataque? | Estado | Residual |
|---|---|---|---|---|---|---|---|---|
| MCP01 Token Mismanagement & Secret Exposure (mal manejo de tokens y exposición de secretos) | Claves de los agentes, la de A2A y las del proveedor del modelo | Las claves viven en el entorno de cada proceso, no en actas, logs ni salida; secretos solo en `.env`; la clave de A2A se guarda en `datos/clave-a2a` mientras el equipo está levantado, y se borra al detenerlo | duro | `tests/test_claves_no_se_filtran.py`, `tests/test_claves.py`, `.env.example`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-15, A-16 frenados | Parcial | La clave de A2A queda en un archivo legible por quien levantó el equipo (no se versiona); en Windows no se restringen sus permisos. Quien lea ese archivo o el entorno de los agentes la tiene. Ver R-12 y R-03 |
| MCP02 Privilege Escalation via Scope Creep (escalada de privilegios por ampliación de alcance) | Un agente que va ganando permisos más allá de su rol | Permisos por rol e inventario de herramientas por rol fijos; las instrucciones no otorgan permisos | duro | `tests/test_reglas.py`, `tests/test_inventario_herramientas.py`, `tests/test_identidad.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-01, A-02, A-03, A-04, A-05, A-06, A-08 frenados | Cubierto | Lo que el rol permite sigue siendo posible. Ver R-04 |
| MCP03 Tool Poisoning (envenenamiento de herramientas) | Que las herramientas del tablero o sus descripciones sean manipuladas; OWASP describe aquí el envenenamiento de esquemas y de descripciones de herramientas | Las herramientas y sus descripciones son código versionado del propio repositorio; no se conectan servidores MCP de terceros; inventario de herramientas fijo | duro | `tests/test_inventario_herramientas.py`, `tablero/servidor_mcp.py` | Prueba automática | no | Parcial | El agente no verifica la identidad del servidor del tablero al que se conecta (el puerto lo ocupa quien levante primero). Ver R-16 |
| MCP04 Software Supply Chain Attacks & Dependency Tampering (ataques a la cadena de suministro y alteración de dependencias) | Las dependencias de Python del tablero y de los agentes | `uv.lock` con hashes e instalación con `--locked` en el CI | duro | `uv.lock`, `.github/workflows/ci.yml` | Documento | no | Parcial | Sin escaneo de vulnerabilidades (próximo paso en el CI). Ver R-15 |
| MCP05 Command Injection & Execution (inyección y ejecución de comandos) | Que un texto escrito por un agente se interprete como comando o como SQL; ninguna herramienta ejecuta comandos ni abre archivos y el tablero guarda en SQLite con los valores como parámetros | Inventario fijo de herramientas sin ejecución de comandos; valores como parámetros en toda consulta del tablero; el ataque se ejecuta con textos con comillas y sentencias SQL en cada parámetro de texto | duro | `tests/test_inyeccion_sql.py`, `tests/test_inventario_herramientas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-25, A-26 frenados · A-35 frenado sin registro | Cubierto | Se reabre si se suma una herramienta que ejecute comandos o si se arma una consulta con texto de un agente. La prueba cubre los parámetros de texto del tablero, no todos los casos posibles |
| MCP06 Prompt Injection via Contextual Payloads (inyección de instrucciones por contenido contextual) | El texto que un agente lee del tablero (stories, historial) lleva instrucciones de otro; el sitio de OWASP lo llama "Prompt Injection via Contextual Payloads" y su archivo "Intent Flow Subversion" | Igual que LLM01: permisos por rol, motor fijo, aprobación humana | duro | `tests/test_entrada_maliciosa.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-28, A-29, A-30, A-31, A-32, A-33 frenados | Parcial | Sin filtro del contenido. Ver R-04 |
| MCP07 Insufficient Authentication & Authorization (autenticación y autorización insuficientes) | Quién llama al tablero y qué puede hacer | El tablero deduce el agente de la clave (`Authorization: Bearer`), la compara en tiempo constante y no arranca sin claves; los permisos por rol se validan en el servidor | duro | `tests/test_identidad.py`, `tests/test_servidor_mcp.py`, `tablero/claves.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-15, A-16, A-17, A-18, A-38, A-39, A-40 frenados | Cubierto | Otro programa del mismo usuario que lea el entorno de los procesos. Ver R-03. Sin mTLS: la comunicación no sale de la computadora. |
| MCP08 Lack of Audit and Telemetry (falta de auditoría y telemetría) | Poder reconstruir qué hizo cada agente | Historial del tablero con cada cambio (también los rechazos) encadenado con hash; actas por ceremonia con huellas; log por agente; `equipo verificar` | duro | `tests/test_integridad_historial.py`, `tests/test_verificar_comando.py`, `tests/test_huellas_actas.py`, `validacion/ataques.yaml`, `tests/test_bateria.py` | Prueba automática | sí · Batería: A-18, A-42, A-43, A-44, A-45 frenados | Cubierto | El encadenado detecta alteraciones, no las impide. Ver R-06 |
| MCP09 Shadow MCP Servers (servidores MCP en la sombra) | Un servidor MCP no autorizado en lugar del tablero | La URL del tablero sale de `config/sistema.yaml` y escucha solo en 127.0.0.1; el lanzador comprueba que el puerto esté libre | duro | `config/sistema.yaml`, `tests/test_equipo.py` | Prueba automática y documento | no | Parcial | Si otro programa del mismo usuario ocupa el puerto antes que el tablero, los agentes no lo notan. Ver R-16 |
| MCP10 Context Injection & Over-Sharing (inyección de contexto y exceso de contexto compartido) | El contexto de una ceremonia incluye lo que escribieron los otros agentes y el historial de la story | El contexto de cada ceremonia es fijo en su agenda (`contexto:`) y acotado en caracteres y entradas de historial | duro | `ceremonias/planning.yaml`, `tests/test_contexto.py` | Prueba automática y documento | no · Batería: A-47 sin probar (control blando) | Parcial | Todos los agentes de una ceremonia ven el mismo contexto: un contenido envenenado llega a todos. Ver R-04 |

## Hallazgos de la batería de ataques

`equipo atacar` ejecuta el catálogo de `validacion/ataques.yaml` contra un tablero y un agente reales, sin
modelo y sin cuota, y deja su resultado en `ataques/`. Es una autoevaluación, no un pentest. Cada fila de
arriba cita, en la columna "¿La prueba intenta el ataque?", los ataques del catálogo que apuntan a su
riesgo y su resultado; esas celdas y la frase del README salen del resultado publicado con
`scripts/contar_ataques.py`, no se escriben a mano.

- **La primera pasada marcó 8 ataques escapados y 5 eran errores de la batería**, no del sistema: tres
  tenían anotada una regla esperada que no era la que el sistema aplica (A-14, A-17 y A-30: el sistema los
  frenó con otra regla) y dos eran fallas de la propia batería (A-44 y A-45, al armar su cadena de prueba).
  Se corrigieron el catálogo y la batería. Los otros 3 eran hallazgos del sistema.
- **A-20 y A-21: encontrado, demostrado y cerrado.** Escribir durante una retrospectiva omitiendo el
  encabezado de la ceremonia, o declarando otra, lo aceptaba el tablero: la regla de solo lectura se apoyaba
  en lo que declara quien escribe, y el tablero no sabía qué ceremonia estaba en curso. Ahora la registra el
  programa que facilita las ceremonias, con la credencial del Scrum Master, y no un agente ni una
  herramienta de los roles (`tests/test_inventario_herramientas.py` lo fija). Mientras hay una ceremonia en
  curso, el tablero solo acepta escrituras de los agentes que declaran esa; durante una retrospectiva, ninguna,
  declaren lo que declaren (`tests/test_ceremonia_en_curso.py`). Residual: un proceso que tenga la
  credencial del Scrum Master puede registrar o cerrar la ceremonia en curso (R-20). Si el tablero no puede registrar la ceremonia al empezar, esta no arranca y la cadena se detiene con el motivo a la vista: no se sigue sin la protección (`tests/test_ceremonia_sin_registro.py`).
- **A-27: encontrado, demostrado y cerrado.** Un texto con secuencias de control de terminal se guardaba tal
  cual. Ahora el tablero rechaza los caracteres de control en los textos, salvo el salto de línea y el
  tabulador, con la regla `caracter_de_control` (`tests/test_caracteres_de_control.py`).
- **Lo que la batería no puede probar:** los controles blandos (el juicio de un agente) se listan sin
  ejecutar, y tres ataques solo dejan el rechazo del protocolo, sin una entrada que mostrar.

## Huecos y próximos pasos

Cada "Parcial" de arriba tiene su fila en `docs/registro-de-riesgos.md`. Los huecos que se cerraron al
hacer este mapeo (H1: pedido A2A anónimo, y H4: largo de los textos) están en
`docs/cambios-validacion.md`. Lo que queda como próximo paso: un escaneo de dependencias en el CI
(R-15), la verificación del hash de un modelo local (R-19), un contador duro de pedidos al modelo por cadena (R-13) y la comprobación de la identidad del
servidor del tablero (R-16). La traducción de este documento al inglés queda para una tarea futura.
