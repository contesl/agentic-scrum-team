# Feature Specification: Versión en inglés

**Feature Branch**: `014-version-en-ingles`

**Created**: 2026-12-29

**Status**: Draft

**Input**: User description: "Spec 014, versión en inglés. Entrada en `docs/entradas-specs/014-version-en-ingles.md`. Que el repositorio público se pueda leer y evaluar sin saber español, sin reemplazar al español, con pruebas que avisen si una traducción se desfasa y con revisión humana del inglés antes de publicar."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Un lector sin español evalúa el proyecto (Priority: P1)

Una persona que revisa el repositorio (revisora, reclutador, lectora del post en inglés) abre el README, ve un enlace "Español · English", entra al README en inglés y entiende qué es el proyecto, cómo probarlo en cinco minutos, qué se validó y qué resultó de la batería de ataques, sin saber español.

**Why this priority**: es el motivo de la spec; sin esto no hay valor.

**Independent Test**: leer solo `README.en.md` y seguir sus enlaces; cada enlace lleva a un documento en inglés si existe, o al original en español con aviso claro de que lo está.

**Acceptance Scenarios**:

1. **Given** el README en español, **When** la lectora lo abre, **Then** ve arriba un enlace a la versión en inglés; y lo mismo a la inversa.
2. **Given** el README en inglés, **When** sigue un enlace a un documento con traducción, **Then** llega a la versión en inglés.
3. **Given** el README en inglés, **When** sigue un enlace a un documento sin traducción (actas, specs, informe de validación, registro de debilidades, registro de cambios), **Then** llega al original en español, y el README explica que esos son evidencia o registros que quedan en español.

---

### User Story 2 - Documentos de gobierno y seguridad en inglés (Priority: P1)

La lectora accede en inglés a la guía paso a paso, la ficha del sistema, el documento de gobierno de IA, el mapeo a OWASP, el registro de riesgos, datos y retiro, y a la política de seguridad (un solo archivo bilingüe).

**Why this priority**: la evaluación del proyecto descansa en estos documentos.

**Independent Test**: existe una versión en inglés de cada documento de la lista, con las mismas secciones, tablas y enlaces que el original.

**Acceptance Scenarios**:

1. **Given** cada documento de la lista, **When** se busca su versión en inglés, **Then** existe junto al original.
2. **Given** `SECURITY.md`, **When** GitHub lo muestra, **Then** contiene ambos idiomas en un solo archivo.
3. **Given** una nota sobre la evidencia en español (actas, backlogs, `ataques/`), **When** la lectora la lee, **Then** sabe cómo interpretar los nombres de secciones y estados.

---

### User Story 3 - Las traducciones no se desfasan en silencio (Priority: P2)

Quien mantiene el repositorio cambia un documento traducido. Si agrega una sección, fila de tabla o enlace en un idioma y no en el otro, una prueba falla y lo señala.

**Why this priority**: sin esto la versión en inglés se pudre en semanas.

**Independent Test**: agregar una sección solo al original en español hace fallar la prueba de sincronía con un mensaje que nombra el documento.

**Acceptance Scenarios**:

1. **Given** un documento y su traducción, **When** difieren los niveles y el orden de los títulos, la cantidad de filas de las tablas principales o los enlaces a archivos del repo, **Then** la prueba falla.
2. **Given** el conteo de pruebas o el resultado de la batería cambian, **When** se corren los scripts de conteo, **Then** actualizan y controlan los dos README, sin números escritos a mano.
3. **Given** `CLAUDE.md`, **When** se lee, **Then** indica actualizar la versión en inglés en el mismo commit que el original.

---

### User Story 4 - La persona revisa el inglés antes de publicar (Priority: P1)

Antes de commitear las traducciones, la persona recibe el glosario fijo y un resumen de las decisiones de traducción dudosas, para revisar el inglés rápido.

**Why this priority**: el inglés es público; nadie lo publica sin revisión humana.

**Independent Test**: el glosario y el resumen existen y se muestran antes del commit de las traducciones.

**Acceptance Scenarios**:

1. **Given** las traducciones terminadas, **When** se pide revisión, **Then** se presentan el glosario y las decisiones dudosas, y no se commitean las traducciones hasta la aprobación.

---

### Edge Cases

- Un documento traducido enlaza a otro que no tiene traducción: el enlace apunta al español.
- Términos que no se traducen: nombres de estados (Draft, Ready, Committed…), comandos, archivos, nombres de ceremonias y de OWASP.
- Lenguaje de autoevaluación: nunca "complies" ni "certified"; sí "mapped to" y "self-assessment".
- Una traducción menciona dominio de la Feature (sala limpia): las pruebas de sala limpia se aplican también al inglés.
- Los números (pruebas, ataques) en los dos README deben coincidir entre sí y con los scripts.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Debe existir `README.en.md`, traducción completa del README (vitrina, recorrido de cinco minutos, "Governance by design for AI agents", validación y batería), y ambos README deben tener arriba un enlace "Español · English".
- **FR-002**: Debe existir una versión en inglés, junto al original, de: guía paso a paso, ficha del sistema, gobierno de IA, mapeo a OWASP (se traduce todo salvo los nombres de OWASP), registro de riesgos, datos y retiro.
- **FR-003**: `SECURITY.md` debe ser un solo archivo bilingüe.
- **FR-004**: Los enlaces de la versión en inglés deben apuntar a la versión en inglés cuando existe, y al original cuando no.
- **FR-005**: No se traducen `roles/`, `ceremonias/` ni `experimento/`; tampoco actas, backlogs ni resultados de `ataques/`, specs, informe de validación, registro de debilidades ni registro de cambios. La versión en inglés debe decirlo y explicar cómo leer la evidencia (nombres de secciones y estados).
- **FR-006**: Estados, comandos y nombres de archivos no cambian.
- **FR-007**: Una prueba de sincronía debe verificar, por cada par documento/traducción: mismos niveles de título en el mismo orden, misma cantidad de filas en las tablas principales y mismos enlaces a archivos del repo; y debe poder controlar el glosario en los títulos.
- **FR-008**: Los conteos de pruebas y el resultado de la batería deben actualizarse y controlarse en los dos README mediante `scripts/contar_pruebas.py` y `scripts/contar_ataques.py`.
- **FR-009**: Las pruebas existentes del README (vitrina, enlaces, conteos, sala limpia, lenguaje de autoevaluación) deben aplicarse también al inglés.
- **FR-010**: `CLAUDE.md` debe incluir una línea: al cambiar un documento traducido, actualizar su versión en inglés en el mismo commit.
- **FR-011**: Debe existir un glosario fijo de términos (acta → minutes; tablero → board; cadena → chain; compuerta → gate; sala limpia → clean room; Definition of Ready, story points y ceremonias como en Scrum), usado de forma consistente.
- **FR-012**: El inglés debe ser técnico y claro, no literal, con el tono del original: honesto con los límites, sin vender.
- **FR-013**: Antes de commitear las traducciones se debe presentar a la persona el glosario y un resumen de decisiones dudosas, y esperar su aprobación.
- **FR-014**: La spec no cambia código fuera de pruebas y scripts de conteo, no traduce mensajes de comandos ni agendas, y no usa el modelo ni gasta cuota.

### Key Entities

- **Documento traducido**: original en español más su versión en inglés; comparten estructura.
- **Glosario**: lista fija de términos del proyecto y su equivalente en inglés.
- **Resumen de decisiones dudosas**: lista de elecciones de traducción que la persona debe validar.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `README.en.md` y los 6 documentos de la lista más `SECURITY.md` bilingüe existen y están enlazados desde los dos README (7 de 7).
- **SC-002**: La prueba de sincronía pasa para el 100 % de los pares y falla en una prueba de control al agregar una sección solo en un idioma.
- **SC-003**: Las pruebas del README aplicadas al inglés pasan; la suite completa está en verde; la batería y la demo terminan OK.
- **SC-004**: Ningún número de pruebas o de ataques de los dos README está escrito a mano: salen de los scripts de conteo y coinciden entre sí.
- **SC-005**: La persona revisó y aprobó el inglés antes de publicar (aprobación registrada en la conversación previa al commit de las traducciones).
- **SC-006**: Cero cambios en `roles/`, `ceremonias/`, `experimento/` y código fuera de pruebas y scripts de conteo.

## Assumptions

- La ubicación de las versiones en inglés (`docs/en/…` o sufijo `.en.md`) la decide el plan.
- El español sigue siendo la versión principal; el inglés la acompaña.
- Las traducciones las prepara Claude Code sin usar el modelo del proyecto ni cuota.
- Los documentos de la lista ya existen y están estables tras la spec 013.
