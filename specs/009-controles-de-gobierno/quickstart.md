# Guía de validación: Controles de gobierno

Comprueba la spec de punta a punta. Detalles en [contracts/](contracts/) y [data-model.md](data-model.md).

## Requisitos

`uv sync`. Todo usa el modelo falso: no hace falta clave de modelo.

## 1. Historial y actas (SC-001)

```bash
uv run pytest tests/test_integridad_historial.py tests/test_huellas_actas.py
```

A mano, con una cadena ya corrida: `uv run python -m tablero.admin verificar` y `uv run python -m equipo verificar <id_cadena>` informan "íntegro"; editar una entrada de la base, borrar las últimas entradas o cambiar un archivo de `actas/<id_cadena>/` y repetir muestra exactamente qué cambió (el recorte del final lo detecta el ancla guardada al cerrar la cadena).

## 2. Falla silenciosa (SC-002)

```bash
uv run pytest tests/test_observaciones.py
```

Una cadena con un sprint ajeno o sin stories comprometidas queda `terminada_con_observaciones` y el comando sale con 1; una correcta queda `terminada`.

## 3. Aprobación humana (SC-003, SC-006)

```bash
uv run pytest tests/test_aprobacion_cadena.py
uv run python scripts/demo_sin_clave.py
```

La demo se detiene antes del Sprint Planning, aprueba con `equipo cadena aprobar` y termina con `DEMO OK`. Repetir `aprobar` para la misma espera no escribe una decisión nueva y avisa. Con `requiere_aprobacion` quitado de `ceremonias/cadena.yaml` la cadena corre sin pedirla.

## 4. Entrada maliciosa y marca (SC-004, SC-005)

```bash
uv run pytest tests/test_entrada_maliciosa.py
```

Ninguna acción fuera del rol se aplica, el motor no saltea pasos ni la compuerta y cada intento queda en el historial. Abrir un `acta.md` o un `resumen.md` nuevo: la primera línea es la marca de contenido generado por IA.

## 5. Todo lo de antes sigue andando (SC-006)

```bash
uv run pytest
uv run ruff check
```

## 6. Gobierno (SC-007, SC-008)

```bash
uv run pytest tests/test_gobierno_ia.py
```

Los siete principios y los once artículos en Cubierto; R-02, R-04 y R-06 en Tratado. Leer el README, la ficha y el comentario de `ceremonias/cadena.yaml`: explican la aprobación en lenguaje simple.
