# Guía de comprobación

Requiere `uv sync`. Nada de esto usa el modelo ni gasta cuota.

```bash
uv run pytest tests/test_seguridad_owasp.py tests/test_vitrina.py tests/test_gobierno_ia.py
uv run ruff check
uv run pytest -m "not lento"      # suite rápida
uv run pytest                     # suite completa
uv run python scripts/correr_experimento.py   # termina con DEMO OK
```

Comprobaciones a mano:

1. Abrir la vitrina del README y seguir el enlace a `docs/seguridad-owasp.md`.
2. Elegir un "Cubierto" y abrir su evidencia.
3. Elegir un "Parcial" y encontrar su `R-nn` en el registro de riesgos.
4. Romper el documento a propósito (quitar un ID, escribir "cumple", citar un archivo inexistente): la prueba de coherencia debe fallar.
