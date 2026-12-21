Calidad del trabajo del equipo: que el DoR pueda salir "no cumplido" cuando corresponde, que las preguntas abiertas se decidan, y medir con métricas que distingan lo que importa.

## Contexto y objetivo
La spec 005 endureció el *cómo* trabajan los agentes y lo comprobó con tres corridas del mismo modelo (`gemini-3.5-flash-lite`, plan gratuito). Resultado: 11 debilidades corregidas, 3 mejoradas, 4 sin cambio y ninguna peor (`docs/informe-validacion.md`, `docs/debilidades-agentes.md`). Quedaron tres huecos que esta spec trata:

1. **El DoR nunca sale "no cumplido" (D5, D10).** En las tres corridas, los 30 criterios salieron cumplidos. Dev Ana registra sus seis criterios de una vez, sin verificarlos en el tablero, y el criterio 9 ("el equipo sabe cómo mostrarla en la Review") no se habla en ningún turno.
2. **Las preguntas abiertas se parquean (D20, hallazgo nuevo).** En la corrida 1 el PO decidió en la Aclaración las tres preguntas que dejaba la entrada. En las dos corridas nuevas esas preguntas quedaron en los fundamentos con dueño PO y nadie las decidió, ni en el Refinement. Hipótesis: la regla de D7 ("decisión o dueño") permite asignar un dueño sin resolver.
3. **Dos métricas no distinguen (M3 y M4).** M3 (variedad de motivos del DoR) quedó en 0,97 a 1,00 aunque ningún criterio salió "no cumplido". M4 (registros duplicados) dio 0 aunque en la corrida 1 se vieron duplicados a mano (R-5 a R-8 repetían R-1 a R-4). Con ellas no se puede afirmar mejora ni empeoramiento en D5, D10 y D19.

**Regla central, igual que en la 005: se endurece el *cómo*, no el *qué*.** Las instrucciones y las agendas dicen cómo se trabaja (verificar antes de registrar, hablar cada criterio de equipo, responder lo que el documento te asigna); nunca contienen pistas del dominio de la Feature (principio IV, sala limpia). Se cumple el principio VI(b) en su versión 1.2.0: primero se corrige la especificación (instrucciones, agendas, conocimiento); el código solo cuando la causa demostrada es del sistema, con su test, la debilidad y la métrica registradas en `docs/cambios-validacion.md`.

**"No cumplido" no es una meta a forzar.** No se busca que salgan criterios rechazados para que la métrica mejore. Se busca que el equipo *verifique y converse* antes de registrar, de modo que un "no cumplido" sea posible y, cuando corresponda, aparezca. La medida es el proceso (se verificó, se habló), no el resultado.

Usuarios:
- El **usuario humano**, que corre la medición, lee el informe y decide si una corrección vale.
- El **equipo de agentes**, que recibe las instrucciones y las agendas corregidas.

## Historia 1 (P1): nuevas métricas que distinguen
Como usuario, quiero métricas que midan lo que importa en el DoR y en los duplicados, para saber con números si una corrección sirvió.

- **M3b. DoR verificado y hablado.** Por story: (a) criterios que el mismo agente registró después de consultar `ver_story` en el mismo turno o el anterior; (b) criterios de equipo (1, 2, 3, 4, 6, 9) que tuvieron al menos un turno de otro agente antes de registrarse; (c) criterio 9 mencionado (palabras de proceso: demostrar, mostrar, Review) antes de su registro; (d) cantidad de "no cumplido" (informativa, sin meta). M3 queda como estaba, para comparar con las corridas viejas.
- **M4b. Duplicados reales.** Pares de registros (riesgo, dependencia, action item) de la misma story o de ceremonias distintas con descripción casi igual. El umbral se **calibra** con el acta de la corrida 1 (los duplicados R-5 a R-8 de esa corrida deben detectarse) y con una corrida sin duplicados conocidos (no debe haber falsos positivos). Se declara como aproximación.
- **M8. Preguntas abiertas sin decidir.** Preguntas del documento de fundamentos con dueño PO que, al final de la cadena, siguen sin decisión registrada en el tablero o en el documento.
- Las métricas nuevas se suman a `equipo medir`; las viejas se mantienen para poder comparar. Se prueban con actas de ejemplo (datos de test), incluida la de la corrida 1.

## Historia 2 (P1): que el DoR se verifique y se hable
Como equipo, queremos que cada criterio del DoR se verifique en el tablero y se converse antes de registrarlo, para que "cumplido" y "no cumplido" signifiquen algo.

- Agenda del Refinement: el paso del DoR se divide en (i) revisión por criterio de equipo, hablada, con la story en curso, y (ii) registro. Cada Dev verifica con `ver_story` lo que va a afirmar (prioridad, formato, estimación, dependencias) antes de registrar.
- El criterio 9 tiene su propio turno: el PO y un Dev dicen cómo se mostraría la story en la Review.
- Las instrucciones de los Devs dejan explícito que "no cumplido" es un resultado válido y que el motivo dice qué falta.
- **Primero agenda e instrucciones.** Si después de ese cambio un agente sigue registrando en bloque, la spec decide en el plan si la causa es del sistema (por ejemplo, un registro sin verificación previa que el tablero podría rechazar) y entonces se corrige el código, con la debilidad y la métrica anotadas.

## Historia 3 (P1): que las preguntas abiertas se decidan
Como equipo, queremos que una pregunta asignada a un rol se responda en la ceremonia siguiente donde ese rol participa, para que no queden parqueadas.

- Las preguntas con dueño se vuelven a leer en el inicio de cada Refinement y de la Planning (el SM las trae del documento de fundamentos).
- El dueño responde con una decisión registrada (tablero o documento) o con una razón explícita y un plazo ("se decide en la ceremonia X porque falta Y"). "Queda con dueño PO" sin más ya no cierra la pregunta.
- La respuesta es del dueño: la spec no dice qué decidir, solo que hay que decidir o justificar.

## Historia 4 (P1): registrar D20 y reordenar el seguimiento
Como usuario, quiero que el hallazgo de la 005 quede como debilidad numerada y con su meta.

- `docs/debilidades-agentes.md` suma **D20** con clasificación, cambio previsto, métrica (M8), valor antes, meta y estado.
- D5, D10 y D19 pasan a medirse con M3b y M4b; se anota el valor antes (de las corridas existentes, recalculado) y la meta.
- Se actualiza `tests/test_debilidades_doc.py` para aceptar D1 a D20 y los estados permitidos.

## Historia 5 (P1): corridas y comparación
Como usuario, quiero comparar contra las corridas existentes sin gastar cuota de más.

- Corridas nuevas con la misma entrada, los mismos requerimientos y el mismo modelo: al menos una, dos si la cuota lo permite (cada cadena usa entre unos 250 y 450 pedidos de 500 por día; no se activa facturación).
- La base de comparación es la corrida 1 (`2026-12-06_11-51-51_cadena`) y, como referencia de lo ya mejorado, 2a y 2b (`2026-12-07_13-39-09_cadena` y `2026-12-08_11-21-34_cadena`). Las métricas nuevas se calculan sobre las tres corridas ya hechas sin volver a correr nada.
- Lectura cualitativa de las actas por una persona, para no confiar solo en las métricas.
- Estados finales de D5, D10, D19 y D20: corregida, mejorada, sin cambio (límite del modelo) o empeoró.

## Historia 6 (P3, opcional): repetir la corrida base
Medir cuánto varía el modelo entre corridas iguales. Se hace solo si sobra cuota. Requiere correr la versión base desde una copia del script fuera del repo (el tag base no incluye `scripts/correr_experimento.py` ni `validacion/`).

## Fuera de alcance
- Cambiar de modelo o de proveedor.
- Un modelo que juzga a otro. Todas las métricas son determinísticas.
- Daily, ejecución del sprint, Review, Retrospective, Jira e interfaz en vivo (spec 007 y siguientes).
- Cualquier cambio que agregue conocimiento del dominio de la Feature a los agentes.

## Reglas generales
- Todo en español; nombres de código en español sin acentos ni ñ (constitución).
- No regresión: M1, M2, M5 y M6 mantienen las metas de la 005 (M1 mayor o igual a 1, M5 igual a 0, M2 y M6 no bajan).
- Los tests de sala limpia y de cambios (`docs/cambios-validacion.md`) siguen en verde; el test de limpieza pública también.
- Las corridas con modelo real son del usuario, no del agente de código.
- Los datos de test no contienen secretos ni datos reales.
