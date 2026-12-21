# Quickstart: validar el programa de agente (spec 002)

Guía para comprobar de punta a punta que la spec 002 funciona. Los detalles están en
[contracts/](contracts/) y [data-model.md](data-model.md).

## Requisitos

- Los de la spec 001 (`uv`, Python 3.13; en CMD, `chcp 65001`).
- `uv sync` desde la raíz del repo.
- Para la sección 5: una API key gratuita de Google AI Studio, o bien Ollama corriendo con un modelo
  descargado.

## 1. Tests automáticos

```text
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Esperado: todo en verde, incluidos los tests de la spec 001 (SC-012), sin Ollama, sin API key y sin
internet (SC-008).

## 2. Equipo con el modelo falso — US2, US3, US4, US7, US8

Copiar `.env.example` a `.env` y completar:

```text
MODELO_PROVEEDOR=falso
MODELO_GUION=tests/guiones/ejemplo.yaml
```

Preparar el tablero (guarda antes una copia del que haya):

```text
uv run python -m tablero.admin copia
uv run python -m tablero.admin reiniciar --si
uv run python -m tablero.admin cargar-feature experimento/spec-001-entrada.md
uv run python -m equipo levantar
```

Esperado: las siete URLs en menos de 1 minuto (SC-009; en las pruebas, entre 20 y 35 segundos). En otra
terminal:

| Paso | Comando | Esperado |
|---|---|---|
| 1 | `uv run python -m equipo mensaje po "Creá una story de prueba"` | El PO crea `US-1`; la terminal del equipo muestra la herramienta aceptada |
| 2 | `uv run python -m equipo mensaje dev-ana "Creá una story"` | El error "no está disponible para vos" y una respuesta que lo explica |
| 3 | `uv run python -m equipo mensaje qe "Consultá al PO" --ceremonia 2026-12-04_10-00-00_refinement` | Se ve la consulta del QE, la respuesta del PO y la final del QE, cada una con su color |
| 4 | `uv run python -m equipo mensaje po "Hola" --ceremonia refinement` | Falla con el formato esperado |
| 5 | `uv run python -m equipo mensaje nadie "Hola"` | Falla y lista los ids válidos |
| 6 | Abrir `http://127.0.0.1:8002/.well-known/agent-card.json` | Agent Card del Product Owner |
| 7 | `uv run python -m equipo detener` | Todo detenido; repetirlo dice que no hay nada que detener |
| 8 | Volver a levantar y presionar Ctrl+C en esa terminal | Todo detenido sin trazas; `detener` dice que no hay nada que detener |

El guion se consume en orden: para repetir, hay que volver a levantar el equipo.

## 3. Errores de configuración — US1, US6

Con el equipo detenido, probar de a uno con `uv run python -m equipo levantar`, y deshacer. Cada caso
tiene que impedir el arranque y nombrar el problema (SC-007):

- Renombrar `roles/qe/instrucciones.md`.
- Agregar `volar` a `herramientas` en `roles/po/agente.yaml`.
- Poner `consultas: [nadie]` en `roles/sm/agente.yaml`.
- Poner `MODELO_PROVEEDOR=claude` sin `ANTHROPIC_API_KEY`.
- Poner `MODELO_PROVEEDOR=compatible` sin `COMPATIBLE_MODELO` ni `COMPATIBLE_API_KEY`.
- Con el tablero apagado: `uv run python -m agente --agente po`.

## 4. Logs — US7

Abrir `logs/qe.log` y `logs/po.log`: se puede reconstruir el paso 3 completo, con la ceremonia, y los
acentos se ven bien (SC-010).

## 5. Prueba final con un modelo real (la corre el usuario)

### Opción A: Google Gemini, plan gratuito

1. Entrar a [Google AI Studio](https://aistudio.google.com/apikey) con una cuenta de Google y crear una
   API key.
2. **No activar la facturación** (billing) del proyecto: así, al llegar al límite, los pedidos se
   rechazan en lugar de cobrarse.
3. Elegir un modelo con plan gratuito (un Gemini Flash). Los nombres cambian seguido: los vigentes
   están en AI Studio. Si el id no existe, el script muestra los más parecidos.
4. Completar `.env`. La key va solo ahí: ese archivo no se sube a git.

   ```text
   MODELO_PROVEEDOR=compatible
   MODELO_GUION=
   COMPATIBLE_MODELO=<id del modelo>
   COMPATIBLE_API_KEY=<la key>
   ```

Los límites (pedidos y tokens por minuto, pedidos por día) se ven en
[AI Studio](https://aistudio.google.com/rate-limit). Son del proyecto: los seis agentes los comparten, y
cada mensaje usa varios pedidos. Al llegar al límite por minuto el agente espera y reintenta, hasta
`TIEMPO_MAXIMO_MODELO`; si se agotó el del día, responde con un error que lo explica. En el plan
gratuito Google puede usar los prompts para mejorar sus productos: no mandar datos personales.

### Opción B: Ollama, sin internet

En `.env`: `MODELO_PROVEEDOR=ollama`, `MODELO_GUION=` vacío y `OLLAMA_MODELO` con un modelo ya
descargado. En una PC sin placa de video conviene uno chico y subir `TIEMPO_MAXIMO_MODELO`,
`TIEMPO_MAXIMO_CONSULTA` y `TIEMPO_MAXIMO_MENSAJE`.

### Recorrido

Con el equipo detenido:

```text
uv run python scripts/recorrido_equipo.py
```

El script revisa primero la configuración, los puertos y el modelo (con Gemini, que la key funcione y
el modelo exista; con Ollama, que esté descargado): si algo falta, lo dice sin tocar el tablero. Después guarda una copia del tablero, lo reinicia, carga una Feature de prueba propia, levanta el
equipo, manda los mensajes, muestra respuestas e historial, detiene todo y termina con un resumen. Al
empezar y al terminar muestra la ruta de la copia. Para volver al tablero anterior, con el equipo
detenido, copiar ese archivo sobre `datos/tablero.db`.

| Comprobación | Qué mira |
|---|---|
| El PO crea una story | El historial tiene una creación aceptada a nombre de `po`, con la ceremonia del mensaje |
| El QE consulta al PO | `logs/po.log` tiene un mensaje recibido de Quality Engineer |
| El agente recuerda | En la misma conversación, una segunda pregunta se responde sin error |
| Cierre | No quedan puertos ocupados |

Con un modelo real el resultado puede variar: si un paso falla, la salida muestra qué hizo el agente.
Que los agentes cumplan bien su rol se valida en la spec 005. El recorrido completo puede tardar
varios minutos.

## 6. Cierre

Dejar `.env` como se prefiera y detener acá para la revisión del usuario (constitución, Flujo de
trabajo).
