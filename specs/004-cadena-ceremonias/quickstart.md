# Quickstart: Cadena de preparación del sprint

Guía para comprobar la spec 004. Contratos: [cadena-yaml](contracts/cadena-yaml.md),
[agenda](contracts/agenda.md), [a2a-cadena](contracts/a2a-cadena.md),
[comando-cadena](contracts/comando-cadena.md), [acta-cadena](contracts/acta-cadena.md).

## 1. Requisitos

- Lo de la spec 003 funcionando (`uv sync`, `.env` con el proveedor).
- `.env`: `MAX_CARACTERES_CONTEXTO` (opcional, por defecto 8000).
- `ceremonias/cadena.yaml` y las agendas nuevas en `ceremonias/`.

## 2. Tests del software (proveedor falso)

```text
uv run pytest -m "not lento"     # rápido, durante la implementación
uv run pytest                    # completo: criterio de terminado (principio VI)
```

Esperado: todo en verde, incluidas las specs 001 a 003. Qué cubre cada archivo: research R21.

## 3. Cadena a mano (proveedor falso o real)

```text
uv run python -m tablero.admin reiniciar
uv run python -m tablero.admin cargar-feature scripts/datos/feature-prueba.md
uv run python -m equipo levantar
uv run python -m equipo cadena iniciar --requerimientos scripts/datos/requerimientos-prueba.md --stories 2
```

Comprobar:

1. La terminal muestra `[0/7] Fundamentos técnicos — empieza` y los ocho eslabones en orden, cada
   uno con cómo terminó, y al final la ruta de `resumen.md` (US1).
2. En `actas/<id>_cadena/`: `cadena.json`, `resumen.md`, `requerimientos.md`, `fundamentos.md` y
   una subcarpeta por eslabón con `acta.json` y `acta.md` (US7).
3. `resumen.md`: tabla de evolución del backlog, compuerta, sprint con goal y comprometido ≤
   capacity, pendiente, tramos. Coincide con `uv run python -m tablero.admin resumen` (SC-005).
4. Detener a mitad (`uv run python -m equipo cadena --detener`) y continuar
   (`uv run python -m equipo cadena continuar`): no se repiten los eslabones terminados, el
   interrumpido se corre completo de nuevo y el resumen muestra dos tramos (US2, SC-003).
5. Iniciar otra con la cortada pendiente: se rechaza con el mensaje de continuar o descartar.
6. `uv run python -m equipo cadena iniciar --requerimientos no-existe.md`: error y nada más.
7. Con el equipo detenido: error y nada más.

## 4. Prueba final del usuario (Gemini)

```text
uv run python scripts/recorrido_cadena.py
uv run python scripts/recorrido_cadena.py --continuar     # si se cortó por cuota
```

Guarda una copia del tablero, lo reinicia, carga la Feature y los requerimientos de prueba propios
(no los del experimento), levanta el equipo, dispara la cadena con `--stories 2` y muestra el
avance. Al final comprueba: actas de todos los eslabones, `fundamentos.md`, compuerta evaluada,
sprint con goal, comprometido ≤ capacity y que la API key no aparece en ningún archivo de la
carpeta. La corre el usuario con `gemini-3.5-flash-lite`; el agente de código no la ejecuta.

## 5. Cuota estimada (plan gratuito)

Un turno usa de 1 a 3 pedidos al modelo, más los de las consultas (spec 003 R15).

| Eslabón | Turnos | Pedidos |
| --- | --- | --- |
| Fundamentos técnicos | 6 a 9 | 10 a 20 |
| Story Writing #1 (6 stories) | 8 a 10 | 20 a 35 |
| Prioritization #1 | 6 a 8 | 15 a 25 |
| Refinement #1 (4 stories) | hasta 140 | 215 a 350 |
| Story Writing #2 | 5 a 10 | 15 a 30 |
| Prioritization #2 | 4 a 8 | 10 a 20 |
| Refinement #2 (1 a 3 stories) | 40 a 110 | 75 a 270 |
| Sprint Planning | 20 a 35 | 40 a 70 |
| **Cadena completa (valores por defecto)** | | **400 a 820** |
| **Prueba final (`--stories 2`)** | | **unos 250 a 450** |

Con 500 pedidos por día (`gemini-3.5-flash-lite`), la cadena completa lleva uno o dos días y la
prueba final probablemente entra en uno. Cuando se agota la cuota, seis turnos seguidos sin
respuesta cortan la cadena (research R10); se continúa al día siguiente. Los límites del plan
gratuito cambian seguido: revisarlos en AI Studio antes de correr.
