# Quickstart: validar la versión en inglés

```bash
uv run pytest tests/test_sincronia_en.py tests/test_vitrina.py tests/test_gobierno_ia.py
uv run python scripts/contar_pruebas.py --comprobar
uv run python scripts/contar_ataques.py --comprobar
uv run ruff check
uv run pytest                      # suite completa, en verde
uv run python -m equipo atacar     # batería OK, sin modelo ni cuota
```

Control manual: abrir `README.en.md`, seguir cada enlace y comprobar que llega al inglés si existe
y al español si no; agregar una sección solo al español y ver fallar la prueba de sincronía
(después, deshacerlo).
