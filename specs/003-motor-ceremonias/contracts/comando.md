# Contrato: comando `equipo ceremonia`

Amplía `specs/002-agente-a2a/contracts/comandos-y-log.md`.

## Uso

```text
uv run python -m equipo ceremonia <nombre> [--stories N]
uv run python -m equipo ceremonia --detener
```

| Argumento | Reglas |
|---|---|
| `nombre` | Una ceremonia de `ceremonias/`. Obligatorio salvo con `--detener` |
| `--stories N` | Entero ≥ 1. Achica `max_stories` de la agenda (si es mayor, manda la agenda) |
| `--detener` | Interrumpe la ceremonia en curso. No va con `nombre` ni `--stories` |

## Comportamiento

1. Valida localmente los argumentos y la agenda (`contracts/agenda.md`). Si algo falla: lo muestra
   y sale con 1, sin mandar nada.
2. Manda el pedido `facilitar` al SM (`contracts/a2a-ceremonia.md` §1) con un tiempo de espera de
   60 segundos. SM no levantado: `Scrum Master no está levantado en <url>. Levantá el equipo con:
   uv run python -m equipo levantar` y sale con 1. Error del SM: lo muestra y sale con 1.
3. Muestra `Ceremonia iniciada: <id>` y sigue el avance leyendo `actas/<id>/acta.json` cada segundo:

```text
[Paso 3.1 Aclaración — US-2]
  #12 Product Owner: La story apunta a ...
  #13 Dev Ana: (pasó)
  #14 Dev Bruno: (no respondió)
[Paso 3.2 Estimación — US-2]
  #15 Dev Ana: Estimación: 3 ...
  ...
Estimación de US-2: 3 story points (registrada por Dev Ana).
```

4. Al terminar muestra el resumen y sale con 0 (`completa`, `timebox`, `sin_candidatas`) o 1
   (`interrumpida`):

```text
Ceremonia <id> terminada: completa (38 de 60 turnos).
  US-2: Ready (3 story points)
  US-3: Refining — faltan los criterios 5, 7
Acta: actas/<id>/acta.md
```

5. **Ctrl+C**: deja de seguir el avance, no detiene la ceremonia. Muestra: `La ceremonia sigue.
   Para detenerla: uv run python -m equipo ceremonia --detener. Acta: actas/<id>/` y sale con 1.
6. Si mientras sigue el avance el acta no cambia y el SM no responde a su Agent Card durante
   `TIEMPO_MAXIMO_TURNO`: `El Scrum Master dejó de responder. El acta quedó en actas/<id>/` y
   sale con 1.

Todo en UTF-8 y sin secretos (el texto ya viene enmascarado en el acta).
