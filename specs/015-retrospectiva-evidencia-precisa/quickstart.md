# Quickstart: validar la spec 015 (sin modelo ni cuota)

```bash
uv run pytest tests/test_detalle_senales.py tests/test_evidencia_coincide.py tests/test_retrospectiva.py tests/test_sala_limpia.py
uv run python scripts/ejemplo_detalle.py 2026-12-29_12-33-11   # imprime el detalle armado con esa cadena
uv run python -m equipo medir 2026-12-29_12-33-11               # M9 sin cambios en sus términos
uv run ruff check
uv run pytest
uv run python -m equipo atacar                                   # sin escapados
```

Resultados esperados: el detalle del 29/12 muestra `M4b·par1` y `M4b·par2` atribuidos al eslabón 7;
la P1 del 29/12 queda «evidencia no coincide»; la misma propuesta sobre `ceremonias/planning.yaml` coincide;
`contexto_recortado` vacío; el ejemplo no contiene términos de `validacion/debilidades.yaml`.

**Corrida real** (solo después de revisar el ejemplo): `uv run python scripts/correr_experimento.py`
con la cuota del día y `equipo cadena aprobar` en la compuerta.
