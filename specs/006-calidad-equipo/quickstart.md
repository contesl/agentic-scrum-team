# Quickstart: validar la spec 006

## Antes de empezar

Copiar `logs/` a una carpeta fuera del repositorio y no borrarlo.

## 1. Tests

```powershell
uv run pytest -m "not lento"
```

Al final de la implementación, una sola vez: `uv run pytest` y `uv run ruff check`.

## 2. Valor antes (sin modelo)

```powershell
uv run python -m equipo medir 2026-12-06_11-51-51_cadena
uv run python -m equipo medir 2026-12-07_13-39-09_cadena
uv run python -m equipo medir 2026-12-08_11-21-34_cadena
```

Esperado: M1 a M7 con los mismos valores del informe de la 005, y las nuevas según [contracts/metricas.md](contracts/metricas.md). En la corrida 1, M4b detecta R-5, R-6 y R-7; en 2b, M8 sale "no aplica".

## 3. Corrida nueva (usuario)

Con la misma entrada, requerimientos y modelo: `uv run python scripts/correr_experimento.py`, una sola cadena por día, después de las 05:00, y nada más con el modelo ese día. Si se corta, seguir al día siguiente con `--continuar`. Después, medirla y compararla con la corrida 1 (`--contra`).

## 4. Lectura de actas

- ¿La revisión del DoR tiene turnos con contenido? ¿Alguien registró ahí?
- ¿El PO y un Dev dijeron cómo mostrar cada story?
- ¿El PO decidió o justificó cada pregunta, y quedó en `fundamentos.md`?
- ¿Cuántos de los pares candidatos de M4b son duplicados de verdad?

Cerrar D5, D10, D19 y D20 en `docs/debilidades-agentes.md` y el informe.
