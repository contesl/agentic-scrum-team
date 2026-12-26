# Quickstart: validar la retrospectiva

Desde la raíz del repositorio. Contratos en [contracts/](contracts/) y datos en [data-model.md](data-model.md).

## Sin modelo

```bash
uv run pytest
uv run ruff check .
uv run python scripts/demo_sin_clave.py
```

Se espera todo en verde. La demo muestra nueve eslabones y el último es la retrospectiva.

## Decidir propuestas (con la cadena de la demo o una real)

```bash
uv run python -m equipo propuestas ver <id_cadena>
uv run python -m equipo propuestas aprobar <id_cadena> P1
uv run python -m equipo propuestas descartar <id_cadena> P2 "ya está cubierto"
uv run python -m equipo verificar <id_cadena>
git status --short roles ceremonias
```

Se espera: las decisiones figuran en `ver`, `verificar` da íntegra y `git status` no muestra cambios en instrucciones ni agendas.

La demo corre en una carpeta temporal: los comandos se corren desde esa carpeta.

## Desactivada

Comentar la línea de `retrospectiva` en `ceremonias/cadena.yaml` y correr la cadena: ocho eslabones, mismo final que antes. Volver a dejar la línea.

## Corrida real (una, con cuota)

```bash
uv run python scripts/correr_experimento.py
uv run python -m equipo propuestas ver <id_cadena>
```

Antes, `validacion/debilidades.yaml` tiene que estar commiteado (research R9).

Revisar a mano:
- SC-004: M9.a en `metricas.md` (M9.b no cuenta) y, leyendo el acta citada, si la coincidencia es real. Anotar los dos valores y su diferencia en `docs/informe-validacion.md`.
- SC-002: cada propuesta completa y no más de 3.
- SC-007: pedidos usados contra los 500 del día.
