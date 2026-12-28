# Guía de comprobación

```bash
uv run python -m equipo atacar          # catálogo completo, tablero temporal, sin modelo
uv run pytest tests/test_regla_en_el_historial.py tests/test_bateria_catalogo.py tests/test_bateria.py
uv run python -m tablero.admin verificar && uv run ruff check
```
