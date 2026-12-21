# Quickstart: Validación y endurecimiento de los agentes

Guía para comprobar la spec 005. Contratos: [comando-medir](contracts/comando-medir.md),
[metricas](contracts/metricas.md), [agenda](contracts/agenda.md),
[contexto-turno](contracts/contexto-turno.md). Decisiones: [research](research.md).

## 1. Requisitos

- Las specs 001 a 004 funcionando (`uv sync`, `.env` con el proveedor).
- Tag de la versión base, **creado por el usuario** una sola vez, antes de tocar instrucciones,
  agendas o motor: `git tag base-experimento-v1` en el commit de la spec 004 terminada. La
  implementación solo lo verifica (T001): que existe y que apunta a un commit sin cambios de la
  spec 005 en `roles/`, `ceremonias/`, el motor ni el agente; si no existe, avisa y se detiene.
- Versión base: la corrida 1 ya existente, `actas/2026-12-06_11-51-51_cadena` (misma versión de código
  que `base-experimento-v1`). Repetirla es opcional: requiere copiar `scripts/correr_experimento.py`
  fuera del repo antes del checkout del tag y volver a copiarlo en `scripts/` después.
- `.env`: `MAX_CARACTERES_CONTEXTO` y `MAX_ENTRADAS_HISTORIAL` son opcionales (por defecto 24000 y 6).

## 2. Tests del software (proveedor falso)

```text
uv run pytest -m "not lento"    # rápido, durante la implementación
uv run pytest                   # completo: criterio de terminado (principio VI a)
uv run pytest --modelo-real     # reservado: esta spec no agrega casos con esa marca
```

Esperado: todo en verde, incluidas las specs 001 a 004. Los tests de la spec 003 que fijaban el
umbral de la segunda ronda se ajustan.

## 3. Medir una cadena (sin modelo)

```text
uv run python -m equipo medir 2026-12-06_11-32-30_cadena
uv run python -m equipo medir 2026-12-06_11-51-51_cadena --contra 2026-12-06_11-32-30_cadena
```

Comprobar:

1. Se escriben `metricas.json` y `metricas.md` en `actas/<id>/` con las siete métricas (US1).
2. Correrlo dos veces da archivos idénticos y no hace ningún pedido a un modelo (SC-001).
3. La corrida 1 da M1 = 0 de 3 y M6 = 3 no unánimes, 0 con segunda ronda (los valores de la
   referencia salen de medir las actas, no de la entrada).
4. Un id que no existe da el mensaje del contrato y no escribe nada.
5. Una cadena cortada se mide y dice qué eslabones faltan.

## 4. Sala limpia

```text
uv run pytest tests/test_sala_limpia.py
```

Falla si algún archivo de instrucciones, conocimiento o agenda contiene un término de
`tests/datos/terminos_prohibidos.txt`; para ver que funciona, agregar uno a una copia temporal y
correr el test.

## 5. Corrida de comprobación (la corre el usuario, con Gemini)

```text
git checkout base-experimento-v1                      # versión base, repetición opcional
uv run python scripts/correr_experimento.py
git checkout 005-validacion-agentes                   # versión corregida
uv run python scripts/correr_experimento.py --contra <id_corrida_1>
uv run python scripts/correr_experimento.py --continuar   # si la cuota cortó la cadena
```

Cada corrida copia el tablero, lo reinicia, carga `experimento/spec-001-entrada.md`, levanta el
equipo, corre la cadena **sin `--stories`** con `experimento/requerimientos-tecnicos.md` y al final
corre `medir`. Con `gemini-3.5-flash-lite`: una cadena de 3 stories usa entre 250 y 450 pedidos y el
plan gratuito da 500 por día; la segunda ronda del planning poker suma unos 20 a 40 pedidos por
story. Cuatro corridas (dos por versión) se reparten en dos o tres días; si no alcanza, una por
versión y el informe lo anota como limitación (FR-027).

## 6. Informe y estados

Con las cadenas medidas, `equipo medir <nuevas> --contra <bases>` arma `comparacion.md`: valores por
corrida, mínimo, máximo y promedio por lado, diferencia y conclusión. Con eso se completa
`docs/debilidades-agentes.md`: cada debilidad queda corregida, mejorada, sin cambio por límite del
modelo o empeoró (US5).
