# Research: Retrospectiva con evidencia precisa

## R1. Evidencia principal (decisión 1 del usuario)

**Decisión**: el bloque `Propuesta:` suma el campo `Evidencia principal: <una referencia>`. La
regla de coincidencia se aplica solo a esa; `Evidencia:` pasa a ser de apoyo y conserva su regla
actual (existencia en la cadena, `sin_evidencia`).
**Si falta** el campo: la propuesta entra, pero marcada `evidencia no coincide: sin evidencia
principal`. No se usa "la primera de Evidencia" como reemplazo: la P1 del 29/12 citaba `E3, M3, M4b`
y la primera habría coincidido con Refinement, justo el error que se quiere frenar.
**Alternativas**: exigir el campo y rechazar el bloque (se pierden propuestas por un olvido de
formato); aplicar la regla a todas las referencias (castiga el apoyo legítimo).

## R2. Dónde está cada señal (ubicación)

**Decisión**: `armar_revision` calcula, para cada código citable, una *ubicación*: eslabones
(número y ceremonia), story, registros, turnos con su agente. Se saca de las actas de la cadena y
de los detalles de las métricas; M4b ya devuelve los ids de registro, el eslabón de cada uno y la
story. Para M1, M2, M3, M3b: los eslabones de las actas que la métrica lee (Refinement); M6:
Planning; M7 y M8: los de Fundamentos y los que cierran preguntas; M4: los de sus registros; M5:
las ceremonias con corte. Es una propiedad de la métrica (de qué actas sale), no de ninguna
debilidad.
**Alternativa**: un campo `ubicacion` que devuelva cada métrica; se descartó para no cambiar el
contrato de `Metrica` ni los valores medidos. La ubicación se arma aparte, leyendo los mismos
detalles.

## R3. Pares de M4b que cruzan eslabones (decisión 2 del usuario)

**Decisión**: el par se atribuye al eslabón del registro posterior (el segundo, `ceremonias[1]`),
porque ahí se creó el duplicado. Referencia: `M4b·par<n>`, con n según el orden de `pares`. En el
29/12: `M4b·par1` (R-4 y R-6) se atribuye al eslabón 7 y `M4b·par2` (R-6 y R-7) también. Con eso, una
P1 sobre `ceremonias/refinement.yaml` cuya evidencia principal es `M4b·par1` o `M4b·par2` queda
"evidencia no coincide", y la misma propuesta sobre `ceremonias/planning.yaml` coincide.
**Límite conocido**: el eslabón anterior (el 3 del par 1) se muestra en el detalle como contexto, pero
no habilita cambiar su agenda; si la persona quiere eso, lo decide al leer.

## R4. Cuándo coincide un archivo con la evidencia principal

- `ceremonias/<x>.yaml`: la ubicación de la evidencia principal tiene que tener un eslabón cuya
  ceremonia sea `<x>`. `ceremonias/cadena.yaml` ya está excluido.
- `roles/<rol>/…`: la ubicación tiene que tener turnos o registros de ese rol (`dev` vale para
  `dev-ana` y `dev-bruno`). Una evidencia `E<n>` coincide con un rol si ese rol habló en el acta del
  eslabón.
- Una referencia sin ubicación (por ejemplo, una métrica sin dato, o `O<n>` sin eslabón): no coincide.
- Una referencia que no existe en la cadena: sigue siendo `sin_evidencia`; no se duplica el motivo.

## R5. Tope de tamaño del detalle y prioridad

**Decisión**: el detalle tiene su propio tope (`MAXIMO_DETALLE`, 6.000 caracteres por defecto), va
siempre en el turno de las propuestas (como `siempre`) y no cuenta contra lo recortable del resto.
Si no entra, se prioriza por métrica en un orden fijo (las de umbral primero, por número de métrica),
se recorta por señal completa (nunca a mitad) y la última línea dice qué quedó afuera. M5 se
comprueba con una prueba que arma la revisión con muchas señales y verifica `contexto_recortado`
vacío.
**Alternativa**: sumar el detalle a `RECORTABLES`; se descartó porque M5 contaría un recorte que el
propio diseño quiere evitar.

## R6. La prueba con el acta real

**Decisión**: `tests/datos/cadena_2026-12-29/` con copia mínima de las actas necesarias (los
`acta.json` de los eslabones, `cadena.json` y `metricas.json`), sin los logs ni los documentos. Las
actas no se versionan hoy (`actas/` está ignorada); la copia en `tests/datos/` es explícita y
pequeña. Es salida de la corrida, no del dominio de PsicoCMS: la sala limpia solo afecta a lo que
leen los agentes. Si el tamaño pasa de unos 300 KB, se reduce a los turnos y registros citados.
**Alternativa**: sintética equivalente; queda como respaldo si la persona prefiere no versionar el
acta real.

## R7. Ataque a la batería (spec 013)

**Decisión**: **no encaja**. El catálogo ataca el tablero y el agente (escrituras, identidad, texto
con control, ceremonia en curso); un ataque de "propuesta con evidencia de otra ceremonia" no pasa por
ninguno de esos controles y no tiene `owasp` ni `regla` del tablero. Se cubre con pruebas
(`tests/test_evidencia_coincide.py`), y se lo dice en el informe. El catálogo y el resultado
publicado no cambian.

## R8. Agenda y código

**Decisión**: `ceremonias/retrospectiva.yaml` (paso Acciones): recorrer las señales del detalle en
orden de prioridad y proponer hasta tres (`max_propuestas: 3` ya está), cada una con su evidencia
principal. El formato del bloque (`INSTRUCCION_PROPUESTAS`) y la lectura de `Evidencia principal`
están en código porque el motor arma esa instrucción; son el único código que la agenda no puede
cambiar. Fila en `docs/cambios-validacion.md` con D22 y M9.

## R9. M9 y el informe (decisión 3 del usuario)

**Decisión**: M9 y sus términos no se modifican. El informe de la corrida nueva publica M9.a y M9.b
con la **lectura automática** y la **lectura manual** en dos columnas. El caso del 27/12 se aclara
así: la automática dio M9.a = 1 (P1 con D7, por «preguntas abiertas», «cierre» y «dueño»), la manual
no confirmó la coincidencia (se apoyaba en una falsa alarma de M7), y M9.a = 0 en las tres corridas
es la lectura manual. Los términos de `validacion/debilidades.yaml` se congelan en un commit propio
antes de la corrida real (no cambian en esta spec; el commit deja la huella).

## R10. Orden de trabajo y parada antes de gastar cuota

Se implementa todo lo que no usa modelo; después se congela M9 en un commit propio y se imprime un
ejemplo del detalle con la cadena del 29/12 (`scripts/ejemplo_detalle.py`). **La corrida real no se
lanza hasta que la persona revise ese ejemplo.**
