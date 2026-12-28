# Feature Specification: Mapeo a OWASP (LLM y agentes)

**Feature Branch**: `012-mapeo-owasp`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Spec 012, mapeo a OWASP. Entrada completa en `docs/entradas-specs/012-mapeo-owasp.md`. Sumar a la matriz de gobierno el mapeo a las listas de riesgos de OWASP para aplicaciones con modelos de lenguaje y para sistemas de agentes, con nombres y versión tomados de las fuentes oficiales. Sin cambiar el modelo ni gastar cuota."

## Fuentes verificadas

Los nombres, la numeración y las fechas se tomaron de las páginas oficiales de OWASP (genai.owasp.org y owasp.org) el 28/12/2026, antes de escribir esta spec. La lectura fue de las páginas web; por decisión de la persona, el documento final cita las páginas oficiales y no los documentos descargables (ver Supuestos).

| Lista | Identificadores | Publicación | Notas de la verificación |
|---|---|---|---|
| OWASP GenAI LLM Top 10 2026 | LLM01 a LLM10 (sufijo `:2026`) | 3 de agosto de 2026 | "v1.0" aparece solo en el nombre del archivo de portada, no en el texto |
| OWASP Top 10 for Agentic Applications 2026 | ASI01 a ASI10 | 9 de diciembre de 2025 | "12.6" aparece solo en nombres de archivo; no se sabe si es versión o compilación |
| OWASP MCP Top 10 | MCP01 a MCP10 (sufijo `:2025`) | sin fecha ni versión declaradas | "Documento vivo"; la hoja de ruta lo ubica en fase beta; la misma página lo clasifica como proyecto de producción |

Nombres oficiales verificados, en orden:

- **LLM 2026**: LLM01 Prompt Injection; LLM02 Sensitive Information Disclosure; LLM03 Excessive Agency; LLM04 Supply Chain; LLM05 Data and Model Poisoning; LLM06 Unbounded Consumption; LLM07 Misinformation; LLM08 Hidden Context Exposure; LLM09 Vector and Embedding Weaknesses; LLM10 Improper Output Handling.
- **Agentes 2026**: ASI01 Agent Goal Hijack; ASI02 Tool Misuse and Exploitation; ASI03 Identity and Privilege Abuse; ASI04 Agentic Supply Chain Vulnerabilities; ASI05 Unexpected Code Execution (RCE); ASI06 Memory & Context Poisoning; ASI07 Insecure Inter-Agent Communication; ASI08 Cascading Failures; ASI09 Human-Agent Trust Exploitation; ASI10 Rogue Agents.
- **MCP**: MCP01 Token Mismanagement & Secret Exposure; MCP02 Privilege Escalation via Scope Creep; MCP03 Tool Poisoning; MCP04 Software Supply Chain Attacks & Dependency Tampering; MCP05 Command Injection & Execution; MCP06 Prompt Injection via Contextual Payloads; MCP07 Insufficient Authentication & Authorization; MCP08 Lack of Audit and Telemetry; MCP09 Shadow MCP Servers; MCP10 Context Injection & Over-Sharing.

**Diferencias con la referencia preliminar de la entrada**: ninguna de fondo. El orden de la lista LLM y los diez nombres coinciden; la fecha "agosto de 2026" queda precisada (3 de agosto). Detalles menores: el nombre oficial de ASI05 lleva "(RCE)" al final; ASI04 es "Agentic Supply Chain Vulnerabilities"; ASI10 es "Rogue Agents" ("agentes fuera de control" es la traducción). Respecto de la edición 2025 del LLM Top 10, desaparece *System Prompt Leakage* y aparece *Hidden Context Exposure* en LLM08; las páginas no dicen si es un renombre o una entrada nueva.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ver, riesgo por riesgo, qué controla el sistema (Priority: P1)

Una persona que evalúa el proyecto (quien lo adopta, lo revisa o lo muestra) abre un único documento de mapeo y encuentra, para cada riesgo de las listas de OWASP, cómo se presenta en este equipo de agentes, qué lo trata, con qué evidencia, en qué estado está y qué queda abierto.

**Why this priority**: es el entregable que distingue al proyecto. Sin el documento, las demás historias no tienen sobre qué apoyarse.

**Independent Test**: abrir el documento y comprobar que las listas están completas, que cada fila tiene estado y evidencia, y que los huecos figuran a la vista.

**Acceptance Scenarios**:

1. **Given** el documento de mapeo, **When** la persona lo lee, **Then** hay una tabla por lista, con una fila por riesgo, y cada fila trae el nombre oficial en inglés, su traducción, cómo se presenta acá, controles, evidencia, tipo de evidencia, estado y residual.
2. **Given** una fila en estado "Cubierto", **When** se sigue su evidencia, **Then** el archivo o documento citado existe y el tipo de evidencia (prueba automática o documento) es el real.
3. **Given** una fila "No aplica en este alcance", **When** se lee, **Then** dice el motivo y la condición que la reactivaría.
4. **Given** una fila "Parcial" o "No cubierto", **When** se busca en el registro de riesgos, **Then** existe su fila allí.
5. **Given** el documento, **When** se lee su encabezado, **Then** cada lista cita su versión (si la declara) y fecha de publicación o de consulta, y el texto se presenta como autoevaluación, sin afirmar cumplimiento ni certificación.

---

### User Story 2 - Cerrar los huecos chicos (Priority: P2)

La persona responsable del proyecto revisa los huecos que el mapeo deja a la vista y aprueba una lista de los que se cierran en esta misma spec porque cuestan poco; el resto queda declarado como residual.

**Why this priority**: convierte el mapeo en mejora real, pero depende de que el mapeo muestre los huecos primero.

**Independent Test**: tomar un hueco de la lista aprobada, comprobar que su prueba falla sin el control y pasa con él, y que el cambio figura en el registro de cambios.

**Acceptance Scenarios**:

1. **Given** el mapeo con sus huecos, **When** termina el plan, **Then** hay una lista propuesta de huecos a cerrar y la persona la aprueba antes de implementar.
2. **Given** un hueco aprobado, **When** se implementa, **Then** tiene su prueba con el proveedor falso y su fila en el registro de cambios de validación.
3. **Given** un hueco grande o no aprobado, **When** termina la spec, **Then** queda como residual declarado en el mapeo y en el registro de riesgos.
4. **Given** un hueco cerrado, **When** se actualiza el mapeo, **Then** su estado y su evidencia reflejan el cambio.

---

### User Story 3 - Que el mapeo no se desfase en silencio (Priority: P2)

Quien mantiene el proyecto tiene una prueba automática que falla si el mapeo pierde coherencia: falta un riesgo, un estado es inválido, una evidencia citada ya no existe o el lenguaje promete de más.

**Why this priority**: sin esta prueba, el documento se desactualiza sin que nadie lo note, y un "Cubierto" sin respaldo daña la credibilidad del proyecto.

**Independent Test**: introducir a propósito cada una de las fallas (quitar un ID, usar un estado inválido, citar un archivo inexistente, escribir "cumple") y comprobar que la prueba falla; con el documento correcto, pasa.

**Acceptance Scenarios**:

1. **Given** cada lista, **When** corre la prueba, **Then** verifica que tiene sus diez IDs, sin faltantes ni repetidos.
2. **Given** cada fila, **When** corre la prueba, **Then** verifica que su estado es uno de los cuatro válidos y que, si no es "No aplica", trae evidencia.
3. **Given** cada archivo de evidencia citado, **When** corre la prueba, **Then** verifica que existe.
4. **Given** el documento completo, **When** corre la prueba, **Then** verifica que no usa "cumple" ni "certificado" y que cita la versión y la fecha de cada lista.

---

### User Story 4 - Que el mapeo se vea desde la vitrina y el README (Priority: P3)

Una persona que llega al repositorio ve, desde la vitrina y el párrafo de gobierno del README, que el proyecto está mapeado también a las listas de OWASP y llega con un clic al documento.

**Why this priority**: da visibilidad, pero solo tiene sentido cuando el mapeo existe y es coherente.

**Independent Test**: abrir la vitrina, seguir el enlace al mapeo y leer el párrafo de gobierno.

**Acceptance Scenarios**:

1. **Given** la vitrina, **When** se lee, **Then** el lugar previsto para la spec 012 está ocupado por el enlace al documento de mapeo.
2. **Given** el párrafo "Gobierno por diseño para agentes de IA", **When** se lee, **Then** menciona las listas de OWASP para LLM y agentes sin crecer de tamaño de forma apreciable.
3. **Given** la prueba de la vitrina, **When** corre, **Then** admite la mención de OWASP pero sigue prohibiendo promesas de cumplimiento.
4. **Given** la ficha del sistema y CLAUDE.md, **When** se revisan, **Then** reflejan la spec 012 donde corresponde.

---

### Edge Cases

- Una lista cambia de nombres o de numeración después de publicada el mapeo: la versión y la fecha citadas permiten saber contra qué edición se evaluó; la actualización es una tarea futura, no automática.
- Una evidencia citada existe pero no prueba lo que se afirma: el estado debe ser "Parcial", no "Cubierto"; el plan verifica cada evidencia leyéndola, no solo comprobando que el archivo exista.
- Un riesgo aplica de forma distinta a este sistema que a una aplicación típica (por ejemplo, no hay recuperación de documentos ni ejecución de código): la fila explica la diferencia en lugar de forzar un estado.
- La lista MCP está en fase beta y puede cambiar: si se incluye, queda marcada como tal y su fecha de lectura figura en el documento.
- Dos riesgos de listas distintas se refieren al mismo control: ambas filas citan la misma evidencia sin duplicar la explicación.
- El cierre de un hueco cambia el comportamiento de las cadenas (por ejemplo, un tope): no debe romper las pruebas existentes ni exigir cuota del modelo.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El proyecto MUST tener un documento de mapeo con una tabla por lista y una fila por riesgo, para la lista LLM 2026 (LLM01 a LLM10) y la de agentes 2026 (ASI01 a ASI10).
- **FR-002**: Cada fila MUST traer: ID y nombre oficial en inglés con su traducción, cómo se presenta en este sistema (o por qué no aplica), controles, evidencia, tipo de evidencia (prueba automática o documento), estado y residual.
- **FR-003**: El estado MUST ser uno de: Cubierto, Parcial, No cubierto, No aplica en este alcance.
- **FR-004**: "Cubierto" MUST usarse solo con evidencia existente, verificada leyéndola; si la evidencia es solo un documento, la fila lo dice.
- **FR-005**: "No aplica en este alcance" MUST explicar el motivo y la condición que reactivaría el riesgo.
- **FR-006**: Todo "Parcial" y "No cubierto" MUST tener su fila en el registro de riesgos, y el documento MUST enlazarse con el de gobierno y con el registro de riesgos sin duplicar sus tablas.
- **FR-007**: Los nombres, la numeración, la versión y la fecha de cada lista MUST tomarse de las fuentes oficiales de OWASP y citarse en el documento; ningún nombre se toma de memoria ni de resúmenes de terceros.
- **FR-008**: El documento MUST presentarse como autoevaluación mapeada a las listas, nunca como cumplimiento, certificación ni auditoría de seguridad, ni como asesoramiento legal, en el mismo lenguaje que el documento de gobierno.
- **FR-009**: El documento MUST incluir también la lista MCP Top 10 (MCP01 a MCP10), con el mismo formato, marcada como documento viviente sin versión declarada y con la fecha de consulta.
- **FR-010**: El plan MUST evaluar los candidatos a hueco de la entrada (autenticación de mensajes entre agentes, tope de pedidos al modelo por corrida, filtrado de instrucciones y agendas en las actas, validación de lo que escribe un agente en el tablero, y la aplicabilidad de ejecución de código y de vectores) y presentar a la persona una lista de huecos a cerrar, que MUST ser aprobada antes de implementar.
- **FR-011**: Cada hueco cerrado MUST llevar su prueba con el proveedor falso y su fila en el registro de cambios de validación; los huecos no cerrados MUST quedar como residual declarado.
- **FR-012**: MUST existir una prueba automática de coherencia del mapeo que compruebe: diez IDs por lista sin faltantes ni repetidos; estado válido y evidencia en toda fila que no sea "No aplica"; existencia de cada archivo citado; ausencia de "cumple" y "certificado"; y versión y fecha citadas por lista.
- **FR-013**: La vitrina MUST enlazar al documento de mapeo en el lugar previsto, y el párrafo de gobierno del README MUST mencionar las listas de OWASP sin agrandarse de forma apreciable.
- **FR-014**: La prueba de la vitrina MUST ajustarse para admitir la mención de OWASP, manteniendo la prohibición de promesas de cumplimiento.
- **FR-015**: La ficha del sistema y CLAUDE.md MUST actualizarse donde corresponda, incluido el recuento de pruebas, que sale de pytest.
- **FR-016**: Todo el trabajo MUST hacerse sin cambiar el modelo ni gastar cuota; todo se comprueba con el proveedor falso, las pruebas y las cadenas ya publicadas.
- **FR-017**: El documento y las nuevas pruebas MUST respetar la sala limpia: nada del dominio de la Feature de PsicoCMS.

### Key Entities

- **Lista de riesgos**: una publicación de OWASP con nombre, versión, fecha de publicación, fuente oficial y diez riesgos.
- **Riesgo**: un elemento de una lista, con ID, nombre oficial en inglés y traducción.
- **Fila de mapeo**: la relación de un riesgo con este sistema: cómo se presenta, controles, evidencia, tipo de evidencia, estado y residual.
- **Evidencia**: un archivo de prueba automática o un documento concreto del repositorio que respalda un control.
- **Hueco**: un riesgo "Parcial" o "No cubierto"; puede cerrarse en esta spec (si es chico y la persona lo aprueba) o quedar como residual en el registro de riesgos.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de los riesgos de las tres listas (30) tiene una fila completa en el documento de mapeo, con sus siete campos.
- **SC-002**: El 100 % de las filas "Cubierto" cita evidencia que existe; cero archivos citados inexistentes.
- **SC-003**: El 100 % de las filas "Parcial" o "No cubierto" tiene su fila correspondiente en el registro de riesgos.
- **SC-004**: La prueba de coherencia falla ante cada una de las cinco fallas introducidas a propósito (ID faltante, estado inválido, evidencia inexistente, palabra prohibida, versión o fecha ausente) y pasa con el documento correcto.
- **SC-005**: Una persona nueva llega desde la vitrina al mapeo de un riesgo concreto en menos de 1 minuto y entiende su estado y su residual sin abrir otro documento.
- **SC-006**: La suite completa de pruebas queda en verde y la demostración termina con DEMO OK, con cero pedidos al modelo real y cero cuota gastada.
- **SC-007**: Cada hueco cerrado en esta spec tiene prueba propia y fila en el registro de cambios; la lista de huecos cerrados fue aprobada por la persona antes de implementar.

## Assumptions

- Es una autoevaluación: el lenguaje es "mapeado a" y "autoevaluación", igual que en el documento de gobierno.
- **Decisión de la persona (28/12/2026):** la lista MCP Top 10 se incluye, marcada como documento vivo sin versión declarada, con la fecha de consulta. La completitud exigida por las pruebas aplica a las tres listas.
- **Decisión de la persona (28/12/2026):** el documento cita los nombres desde las páginas oficiales, con su enlace y "consultada el 28/12/2026", no desde los documentos descargables, porque el botón de descarga de la página 2026 enlaza al documento descargable de 2025. Esa anomalía queda anotada en el documento.
- **Decisión de la persona (28/12/2026):** *Hidden Context Exposure* (LLM08) se mapea como figura en 2026, con una nota de que en 2025 ese lugar era *System Prompt Leakage*, sin afirmar si es un renombre.
- Las versiones "v1.0" (LLM) y "12.6" (agentes) no se declaran en el texto de las páginas oficiales; el documento cita la fecha de publicación, y la versión solo con la aclaración de dónde aparece.
- Las traducciones al español de los nombres son propias del proyecto; el nombre oficial en inglés es el que identifica el riesgo.
- La evidencia de la entrada (R-04, pruebas de identidad, de claves, historial encadenado, `uv.lock`, marca de contenido generado por IA, `terminada_con_observaciones`) se verifica en el plan, no se da por hecha.
- Los huecos candidatos son hipótesis; el plan los confirma o los descarta leyendo el código y las pruebas.
- La traducción del documento al inglés queda fuera de esta spec (va en la última tarea) y no se hace pentest, auditoría externa ni certificación.
- Existen el documento de gobierno, el registro de riesgos, el registro de cambios de validación, la vitrina con su lugar previsto y la prueba de gobierno que sirve de modelo.
