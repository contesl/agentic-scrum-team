# Contrato: `backlog.md`

Markdown simple que GitHub muestra bien. Sin HTML. UTF-8, saltos `\n`. Sin secretos (pasa por el mismo `ocultar` que las actas).

## Estructura

```text
> Contenido generado por IA (proveedor: <p>, modelo: <m>). Revisalo antes de usarlo.

# Backlog: <id_cadena>

## Datos
- Cadena: <id> (<estado>)  ·  resumen: resumen.md
- Feature: <F-n> — <título> (prioridad <n>)
- Sprint: <S-n> "<nombre>", <inicio> a <fin>, capacity <n>, comprometido <n>
- Goal: <sprint_goal>                      (o «No se creó ningún sprint.»)
- Retrospectiva: <n> propuestas: <a> aprobadas, <d> descartadas, <p> pendientes  ·  decisiones.json
                                          (o «sin retrospectiva» / «no quedó ninguna propuesta»;
                                          el enlace solo si decisiones.json existe)

## Resumen
| Story | Título | Estado | Story points | Prioridad | Sprint |
|---|---|---|---|---|---|
| [US-1](#us-1) | ... | ... | ... | ... | ... |

## US-1

**<título>**

- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 1 · **Sprint**: S-1
- **Creada en**: Story Writing #1 · **Lista en**: Backlog Refinement #1
- **Datos sensibles**: sí · **Riesgo**: 3 · **Tipo**: Business

### Historia de usuario
> <descripción>

### Criterios de aceptación
- **Dado** ...
- **Cuando** ...
- **Entonces** ...

### Definition of Ready
| Criterio | Cumplido | Motivo | Quién |
|---|---|---|---|
| 1 | sí | ... | po |
Excepciones: ninguna   (o el motivo)

### Riesgos, dependencias y action items
- **R-1** · riesgo · abierto · responsable: ta — <descripción>

### Cambios rechazados
n cambios rechazados   (solo si hay)

## Lo que no se pudo reconstruir
(solo si hay: actas que faltan, stories sin creación en las actas)

---
Reconstruido desde las actas de la cadena (<n> cambios aceptados, <m> rechazados). No incluye lo que se haya hecho en el tablero fuera de las ceremonias. <k> cambios aceptados no se muestran (campo no reconocido).   (la última frase, solo si k > 0)
```

## Reglas

- El ancla de cada ficha es el id de la story en minúsculas: en GitHub el ancla de un título lleva todo su texto, así que el título de la ficha es solo el id (`## US-1`, que se enlaza con `#us-1`) y el título de la story va debajo, en negrita.
- Las stories van en orden de id. Un criterio sin ninguna línea reconocida se muestra tal cual, con sus saltos de línea.
- En la tabla resumen y en la del DoR se escapa `|` y los saltos de línea pasan a espacios.
- Una línea de texto libre que empiece con `#`, `>`, `-`, `*`, `+` o `|` se escapa para que no cambie la estructura del documento (los guiones y los asteriscos propios de las viñetas de los criterios se conservan como viñetas).
- Cadena sin stories: la sección «Resumen» dice «No hay stories en las actas de esta cadena.» y no hay fichas.
- Cadena sin sprint: «No se creó ningún sprint.».
