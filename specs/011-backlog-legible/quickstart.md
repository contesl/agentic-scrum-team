# Guía de validación: Backlog legible y vitrina

Todo sin modelo y sin cuota. Desde la raíz del repositorio.

## 1. Pruebas de la spec (con el proveedor falso)

```bash
uv run pytest tests/test_backlog.py tests/test_backlog_comando.py tests/test_vitrina.py tests/test_contar_pruebas.py
uv run pytest tests/test_huellas_actas.py tests/test_verificar_comando.py
uv run ruff check
```

Esperado: todo en verde. `test_backlog.py` compara el backlog reconstruido de una cadena con el tablero al cerrar (SC-001) y cubre cadena cortada y continuada, actas que faltan, campos desconocidos y texto con `|`, `#` y saltos de línea.

## 2. El backlog de la cadena de ejemplo

```bash
uv run python -m equipo backlog 2026-12-27_11-28-53_cadena
uv run python -m equipo verificar 2026-12-27_11-28-53_cadena
```

Esperado: `Backlog de 2026-12-27_11-28-53_cadena: actas/2026-12-27_11-28-53_cadena/backlog.md (3 stories).` y después «íntegra» (el `backlog.md` no figura en las huellas de esa cadena y `verificar` lo ignora). Abrir el archivo: tres fichas, con DoR, riesgos y dependencias, el Sprint 1 con goal y 16 puntos. Repetir el primer comando: no cambia nada.

## 3. Las siete cadenas publicadas, en una pasada

```bash
uv run python -m equipo backlog 2026-12-06_11-51-51_cadena 2026-12-07_13-39-09_cadena 2026-12-08_11-21-34_cadena 2026-12-09_18-42-45_cadena 2026-12-10_17-56-35_cadena 2026-12-26_13-46-29_cadena 2026-12-27_11-28-53_cadena
```

Esperado: siete líneas «Backlog de …», sin errores, y el equipo puede estar detenido. Con una cadena que no existe: error y no se escribe nada de las demás.

## 4. Cadena nueva con el modelo falso (cierre con huellas)

```bash
uv run python scripts/demo_sin_clave.py
```

Esperado: «DEMO OK». La carpeta de la cadena trae `backlog.md` y `equipo verificar` da «íntegra» incluyendo `backlog.md` entre los archivos verificados.

## 5. Publicación y limpieza

```bash
git check-ignore -v actas/2026-12-27_11-28-53_cadena/backlog.md
git check-ignore -v actas/2026-12-27_11-08-42_cadena/resumen.md
uv run pytest tests/test_limpieza_publica.py
```

Esperado: el primero no imprime nada (no se ignora); el segundo sí (no se publica); la prueba de limpieza en verde con los `backlog.md` nuevos.

## 6. Vitrina

Abrir el README en GitHub o en el editor: el párrafo debajo del título, la sección «Vitrina» y sus cinco pasos con un clic cada uno. `uv run pytest tests/test_vitrina.py` comprueba que ningún enlace está roto ni ignorado.

## 7. Conteos de pruebas

```bash
uv run python scripts/contar_pruebas.py --comprobar
uv run python scripts/contar_pruebas.py --escribir
uv run pytest -m "not lento"
uv run pytest
```

Esperado: `--comprobar` marca la diferencia antes de escribir y no la marca después; las dos corridas informan las mismas cantidades que quedaron en el README y en CLAUDE.md.

## 8. Cierre

Suite completa, `ruff check`, demo y CI en verde.
