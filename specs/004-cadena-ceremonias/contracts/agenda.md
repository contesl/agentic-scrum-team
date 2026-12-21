# Contrato: agendas (cambios a la spec 003)

Amplía `specs/003-motor-ceremonias/contracts/agenda.md`. Lo que no se nombra acá no cambia;
`refinement.yaml` sigue siendo válida sin tocarla.

## Campos nuevos de la agenda

```yaml
nombre: story-writing
titulo: Story Writing                    # opcional; nombre legible para avance y resumen
criterio_entrada:
  features: true                          # nuevo: alcanza con que haya una Feature
contexto: [features, requerimientos, fundamentos, backlog]  # bloques que arma el motor (research R4)
max_stories_nuevas: true                  # limita crear_story con el parámetro de la cadena
segunda_vuelta:                           # opcional: reemplaza para la vuelta 2
  criterio_entrada:
    estados: [Refining]
  contexto: [features, requerimientos, fundamentos, backlog, dor_faltante]
```

| Campo | Reglas |
| --- | --- |
| `criterio_entrada` | exactamente uno: `estados: [..]` (spec 003) o `features: true` |
| `contexto` | lista sin repetir de `features`, `requerimientos`, `fundamentos`, `backlog`, `dor_faltante`, `compuerta`, `sprint` |
| `max_stories_nuevas` | `true` o `false`; solo si algún participante tiene `crear_story` |
| `segunda_vuelta` | diccionario con `criterio_entrada` y/o `contexto`, con las mismas reglas |
| `titulo` | texto no vacío |

`sprint` y `compuerta` en `contexto` exigen un paso `pull` en la agenda; `pull` exige ambos.

## Tipos de paso nuevos

```yaml
- nombre: Documento de fundamentos
  tipo: documento
  responsable: ta
  archivo: fundamentos.md
  se_espera: >-
    Escribí el documento de fundamentos técnicos completo, en Markdown, con tres secciones:
    Principios técnicos, Decisiones y Preguntas abiertas y riesgos. …

- nombre: Pull
  tipo: pull
  responsable: sm
  participantes: [dev-ana, dev-bruno, qe, ta]
  max_vueltas: 3
  se_espera: >-
    Tomá, en orden de prioridad, una story lista que entre en lo que queda de capacity. …
```

| Tipo | Obligatorios | Prohibidos | Validación |
| --- | --- | --- | --- |
| `documento` | `archivo` (`[a-z0-9-]+\.md`) | `participantes`, `max_vueltas` | no dentro de `por_story` |
| `pull` | `participantes` (roles TA, QE o Dev), `max_vueltas` ≥ 1 | `archivo` | no dentro de `por_story`; uno por agenda |

Mensajes nuevos (formato de la spec 003):

- `<ruta>, paso 3 ("Documento de fundamentos"): falta 'archivo'.`
- `<ruta>, paso 3 ("Documento de fundamentos"): 'archivo' tiene que ser un nombre .md sin carpetas.`
- `<ruta>, paso 4 ("Pull"): 'po' no es del Dev Team; en un paso pull participan TA, QE y Devs.`
- `<ruta>: solo puede haber un paso pull.`
- `<ruta>: el contexto 'sprint' necesita un paso pull.`
- `<ruta>: contexto desconocido 'historia'. Contextos válidos: features, requerimientos, …`
- `<ruta>: 'criterio_entrada' lleva 'estados' o 'features: true', no los dos.`

## Agendas nuevas (resumen; textos completos en los archivos)

| Agenda | Participantes | Entrada | Contexto | Pasos |
| --- | --- | --- | --- | --- |
| `fundamentos` | ta, qe, po, sm | `features: true` | features, requerimientos | Propuesta técnica (exposición TA) · Aportes (discusión qe, po, ta; 2 vueltas) · Documento de fundamentos (documento TA) · Cierre (SM) |
| `story-writing` | po, ta, qe, sm | `features: true`; vuelta 2: `estados: [Refining]` | features, requerimientos, fundamentos, backlog; vuelta 2 + dor_faltante | Escritura (exposición PO) · Revisión (discusión ta, qe, po; 2 vueltas) · Cierre (SM) |
| `prioritization` | po, ta, qe, sm | `estados: [Draft]` | features, requerimientos, fundamentos, backlog | Propuesta de prioridades (exposición PO) · Opiniones (discusión ta, qe, po; 1 vuelta) · Decisión (exposición PO) · Cierre (SM) |
| `planning` | sm, po, dev-ana, dev-bruno, qe, ta | `features: true` | features, requerimientos, fundamentos, backlog, compuerta, sprint | Compuerta y faltantes (discusión sm, po; 1 vuelta) · Creación del sprint (exposición SM) · Objetivo y candidatas (exposición PO) · Pull (pull; 3 vueltas) · Sprint goal, riesgos y dependencias (discusión po, dev-ana, dev-bruno, qe, ta, sm; 1 vuelta) · Registro del sprint goal (exposición SM) · Cierre (SM) |

**`refinement.yaml` (spec 003)**: suma `contexto: [features, requerimientos, fundamentos]`; nada
más cambia. En una corrida suelta solo aparece la Feature (los bloques sin datos no se muestran).

`max_turnos` por defecto: fundamentos 20, story-writing 20, prioritization 16, planning 50.
`facilitador: sm` en todas.
