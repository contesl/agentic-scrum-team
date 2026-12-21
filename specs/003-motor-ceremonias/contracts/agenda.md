# Contrato: agenda de una ceremonia (`ceremonias/<nombre>.yaml`)

Archivo YAML en UTF-8. Lo valida `ceremonia/agenda.py` al arrancar el SM y antes de cada corrida
(FR-009). Modelo de datos: `data-model.md` (Agenda, Paso).

## Formato

```yaml
nombre: refinement                # igual al nombre del archivo
objetivo: <texto>
facilitador: sm
participantes: [po, sm, ta, qe, dev-ana, dev-bruno]
criterio_entrada:
  estados: [Prioritized, Refining]
criterio_salida: <texto>
max_turnos: 60                    # de toda la corrida, incluido el cierre
max_stories: 3
pasos:
  - nombre: <texto>
    tipo: exposicion | discusion | ronda_independiente | por_story | cierre
    responsable: <id>
    participantes: [<id>, ...]    # orden de los turnos; en exposicion/cierre se omite (= responsable)
    se_espera: <texto para los agentes>
    max_vueltas: <n>              # solo discusion
    estimacion: true              # solo ronda_independiente, opcional
    max_turnos: <n>               # solo por_story
    pasos: [...]                  # solo por_story
```

## Validación: mensajes de error

Todos los problemas juntos, uno por línea, con el archivo y la ubicación del paso
(`pasos[3].pasos[2]` y su nombre). Ejemplos:

| Problema | Mensaje |
|---|---|
| No existe el archivo | `La ceremonia 'x' no existe. Ceremonias disponibles: refinement.` |
| YAML mal formado | `El archivo ceremonias/x.yaml está mal formado: <detalle>` |
| Falta un campo | `ceremonias/x.yaml: falta 'objetivo'.` |
| `nombre` ≠ archivo | `ceremonias/x.yaml: 'nombre' tiene que ser 'x'.` |
| Tipo desconocido | `ceremonias/x.yaml, paso 2 ("Ajuste"): tipo 'debate' desconocido. Tipos válidos: exposicion, discusion, ronda_independiente, por_story, cierre.` |
| Agente inexistente | `ceremonias/x.yaml, paso 1 ("Presentación"): 'pm' no es un agente de config/equipo.yaml.` |
| Participante fuera de la agenda | `... : 'qe' no está en los participantes de la ceremonia.` |
| Límite inválido | `... : 'max_vueltas' tiene que ser un número entero, 1 o más.` |
| Estructura | `... : un paso por_story necesita al menos un paso adentro.` / `... : no puede haber un por_story dentro de otro.` / `ceremonias/x.yaml: tiene que haber un único paso cierre y tiene que ser el último.` |
| Estado inválido | `ceremonias/x.yaml: 'criterio_entrada' tiene un estado inválido: Aprobada.` |
| Facilitador sin permiso | `ceremonias/x.yaml: 'facilitador' es 'po', pero roles/po/agente.yaml no tiene 'facilita: [x]'.` |

## Agenda del Backlog Refinement (`ceremonias/refinement.yaml`)

Textos solo de proceso (sala limpia). Fuente: material de referencia de Scrum (`docs/diseno.md` §4),
RACI, DoR (`docs/diseno.md` §5) y estados (`docs/user-stories-y-estados.md`).
Redacción final en la implementación; estructura y límites fijos:

| # | Paso | Tipo | Responsable | Participantes (orden) | Límite | Qué se espera (resumen) |
|---|---|---|---|---|---|---|
| 1 | Presentación de candidatas | exposicion | po | po | 1 turno | Presentar las candidatas (Prioritized e Refining) y pasar las Prioritized a Refining |
| 2 | Ajuste de candidatas | discusion | po | po, ta, qe, dev-ana, dev-bruno, sm | 2 vueltas | Proponer sacar, dividir o reordenar candidatas; el PO aplica en el tablero lo que acuerden |
| 3 | Refinamiento por story | por_story | sm | — | 40 turnos por story | — |
| 3.1 | Aclaración | discusion | po | po, dev-ana, dev-bruno, qe, ta, sm | 2 vueltas | El PO aclara descripción y criterios de aceptación; el equipo pregunta; el PO edita la story si hace falta |
| 3.2 | Estimación (planning poker) | ronda_independiente, `estimacion: true` | sm | dev-ana, dev-bruno, qe, ta | 1 ronda (+1 vuelta y 1 re-estimación si diverge) | Responder `Estimación: <n>` (1, 2, 3, 5, 8, 13, 21) y una justificación breve |
| 3.3 | Dependencias, riesgos y action items | discusion | ta | ta, dev-ana, dev-bruno, qe, po, sm | 1 vuelta | Registrar en el tablero con `crear_registro` lo que se identifique |
| 3.4 | Definition of Ready | discusion | sm | qe, ta, dev-ana, dev-bruno, sm | 1 vuelta | Cada dueño registra sus criterios con `registrar_dor`: QE 5 y 8, TA 7, Devs 1 a 4, 6 y 9, SM 10 |
| 3.5 | Ready | exposicion | sm | sm | 1 turno | Si cumple los 10 criterios y tiene story points, pasarla a Ready; si no, decir qué falta |
| 4 | Cierre | cierre | sm | sm | 1 turno (reservado) | Resumir decisiones, stories en Ready y lo que falta para las demás |

`max_turnos: 60`, `max_stories: 3`. El orden de los participantes está elegido para que hable
primero quien tiene la información (el PO en la aclaración, el TA en dependencias, los dueños antes
que el SM en el DoR) y es siempre el mismo.

### Decisiones de proceso de esta agenda

- **Criterios del DoR compartidos (1 a 4, 6 y 9)**: el tablero deja que los registre el SM, el TA,
  el QE o los Dev (`tablero.reglas.DUENOS_DOR`). En esta agenda **los registran los Devs** (Dev Ana
  y Dev Bruno), porque son los que estiman, conocen el tamaño y las dependencias y van a
  desarrollar la story. Los exclusivos siguen al tablero: QE 5 y 8, TA 7, SM 10. Es una decisión
  del proceso, no una regla del tablero: si otro rol con permiso registra uno de esos criterios, el
  tablero lo acepta y queda en el acta.
- **Paso a Ready**: lo hace el SM (research R16), aunque el tablero también se lo
  permite al Dev Team.
