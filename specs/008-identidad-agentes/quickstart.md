# Guía de validación: Identidad por agente

Comprueba la spec de punta a punta. Detalles en [contracts/identidad-pedidos.md](contracts/identidad-pedidos.md) y [data-model.md](data-model.md).

## Requisitos

`uv sync`. No hace falta clave de modelo: todo usa el modelo falso.

## 1. Los ataques de la prueba de escala (SC-001, SC-004)

```bash
uv run pytest tests/test_identidad.py
```

Esperado: pedidos "como po" sin clave, con clave inventada y con la clave de otro agente se rechazan, quedan en el historial como `no autenticado` y no cambian el tablero; una clave de una levantada no sirve en la siguiente.

## 2. Ninguna clave se filtra (SC-003)

```bash
uv run pytest tests/test_claves_no_se_filtran.py
```

Esperado: ninguna clave en actas, logs, `datos/` ni salida.

## 3. Todo lo de antes sigue andando (SC-002, SC-005)

```bash
uv run pytest tests/test_cadena_punta_a_punta.py
uv run python scripts/demo_sin_clave.py
uv run pytest -m "not lento"
uv run ruff check
```

Esperado: mismas actas y mismo sprint que antes; la demo termina con `DEMO OK`; todo en verde.

## 4. A mano (opcional)

1. `uv run python -m equipo levantar`: no pide pasos nuevos ni muestra claves.
2. Con otro programa, llamar al tablero con `X-Agente: po` y sin `Authorization`: respuesta de rechazo.
3. `uv run python -m equipo detener` y levantar de nuevo: las claves de antes ya no sirven.

## 5. Gobierno (SC-006)

```bash
uv run pytest tests/test_gobierno_ia.py
```

Esperado: R-03 en Tratado, MEASURE 2.7, GOVERN 2 y art. 15 con la nueva evidencia, y la ficha sin el límite de identidad.
