# Contrato: configuración

Archivos en UTF-8, relativos al directorio de trabajo. Extiende
[el contrato de la spec 001](../../001-tablero-mcp/contracts/configuracion.md) sin cambiar lo que
usa el tablero.

## `config/sistema.yaml`

Único archivo de puertos.

```yaml
tablero:              # sin cambios
  host: 127.0.0.1
  puerto: 8100
  base_datos: datos/tablero.db
  copias: datos/copias
agentes:
  host: 127.0.0.1
  puertos:
    sm: 8001
    po: 8002
    ta: 8003
    qe: 8004
    dev-ana: 8005
    dev-bruno: 8006
lanzador:
  puerto: 8000
```

## `config/equipo.yaml`

Se agrega `personalidad` (opcional; obligatoria de hecho para los dos Developers, que comparten rol).

```yaml
  - id: dev-ana
    nombre: Dev Ana
    rol: Dev
    personalidad: >
      Sos rápida y optimista. Tendés a estimar bajo, proponés soluciones simples y empujás a avanzar.
  - id: dev-bruno
    nombre: Dev Bruno
    rol: Dev
    personalidad: >
      Sos cauteloso. Estimás más alto y preguntás por casos borde, dependencias y riesgos técnicos.
```

## `roles/<rol>/agente.yaml`

Carpetas: `sm`, `po`, `ta`, `qe`, `dev` (el rol de `equipo.yaml` en minúsculas).

```yaml
descripcion: Quality Engineer del equipo. Cuida los estándares de testing.
cuando_consultarlo: Dudas sobre testing, criterios de aceptación verificables y DoD.
skills:
  - id: revisar-testeabilidad
    nombre: Revisar testeabilidad
    descripcion: Revisa si una story y sus criterios de aceptación se pueden probar.
    etiquetas: [testing, refinement]
herramientas:
  - ver_story
  - registrar_dor
consultas: todos        # o una lista: [po, ta]
```

### Herramientas del tablero por rol (FR-007)

Salen del contrato de herramientas y de `tablero/reglas.py` (spec 001).

| Herramientas | SM | PO | TA | QE | Dev |
|---|---|---|---|---|---|
| `listar_features`, `ver_feature`, `listar_stories`, `ver_story`, `ver_resumen`, `listar_sprints`, `ver_sprint`, `ver_historial` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `crear_registro`, `cerrar_registro`, `cambiar_estado` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `crear_story`, `editar_story` | | ✓ | | | |
| `crear_sprint`, `editar_sprint` | ✓ | | | | |
| `registrar_dor`, `asignar_sprint`, `quitar_sprint`, `marcar_bloqueo` | ✓ | | ✓ | ✓ | ✓ |
| `estimar_story`, `tomar_story`, `soltar_story` | | | ✓ | ✓ | ✓ |

Configuración inicial de `consultas`: `todos` en los cinco roles.

## `.env`

Formato `CLAVE=valor`, con `#` para comentarios. No se versiona. `.env.example` lista todas las
variables sin valores. Una variable vacía o ausente usa el valor por defecto. No se lee el entorno
del sistema.

| Variable | Por defecto | Valores |
|---|---|---|
| `MODELO_PROVEEDOR` | `ollama` | `falso`, `ollama`, `compatible`, `claude` |
| `MODELO_GUION` | — | Archivo del guion; obligatorio con `falso` |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | URL |
| `OLLAMA_MODELO` | `qwen3:8b` | Modelo instalado |
| `OLLAMA_RAZONAMIENTO` | `si` | `si`, `no` |
| `OLLAMA_CONTEXTO` | `16384` | Entero > `MAX_TOKENS_RESPUESTA` |
| `COMPATIBLE_URL` | `https://generativelanguage.googleapis.com/v1beta/openai/` | URL base de una API compatible con OpenAI (http o https). Por defecto, Google Gemini |
| `COMPATIBLE_MODELO` | — | Obligatoria con `compatible`. Id del modelo (p. ej. un Gemini Flash del plan gratuito) |
| `COMPATIBLE_API_KEY` | — | Obligatoria con `compatible`. Secreta |
| `COMPATIBLE_CONTEXTO` | `32768` | Entero > `MAX_TOKENS_RESPUESTA`. Tokens de contexto que usa el agente (se mantiene bajo para cuidar la cuota por minuto del plan gratuito) |
| `CLAUDE_MODELO` | `claude-opus-5-5` | Id de modelo |
| `CLAUDE_ESFUERZO` | `medium` | `low`, `medium`, `high`, `xhigh`, `max`, `ninguno` (no se envía); vacía es `medium` |
| `ANTHROPIC_API_KEY` | — | Obligatoria con `claude`. Secreta |
| `MAX_LLAMADAS_HERRAMIENTAS` | `10` | Entero ≥ 1 |
| `MAX_TOKENS_RESPUESTA` | `4096` (Ollama y compatible), `16000` (Claude) | Entero ≥ 1 |
| `MAX_PROFUNDIDAD_CONSULTAS` | `2` | Entero ≥ 0 |
| `TIEMPO_MAXIMO_MODELO` | `300` | Segundos > 0 |
| `TIEMPO_MAXIMO_CONSULTA` | `600` | Segundos > 0 |
| `TIEMPO_MAXIMO_MENSAJE` | `1800` | Segundos > 0 |
| `TIEMPO_MAXIMO_ARRANQUE` | `60` | Segundos > 0. Plazo total para el tablero y los agentes |

## Guion del proveedor falso

```yaml
po:                                  # id del agente
  - llamadas:
      - herramienta: listar_features
        argumentos: {}
  - texto: Hay una Feature cargada.
qe:
  - cuando: criterio                 # opcional: texto contenido en el mensaje en curso
    llamadas:
      - herramienta: consultar_po
        argumentos: {pregunta: "¿Qué pasa si falla?"}
  - texto: El PO respondió.
```

Cada respuesta se usa una sola vez, en orden. Admite también `cortada: true` para simular el corte
por tokens. Guion agotado: `El guion del modelo falso no tiene más respuestas para <id>.`

## Validación al arrancar

El agente no arranca (código 1, mensaje en stderr) y muestra **todos** los problemas que encontró,
cada uno con su archivo o variable:

- id que no está en `equipo.yaml` (lista los válidos);
- falta la carpeta del rol, `instrucciones.md` o `agente.yaml`, o están vacíos (`conocimiento/` puede
  faltar);
- dato faltante o inválido en `agente.yaml`; tipo de archivo no admitido en `conocimiento/`;
- agente consultable que no existe; `agente.yaml` inválido en el rol de un consultable;
- puerto faltante, inválido o repetido;
- variable de `.env` inválida o faltante (nombra la variable, nunca muestra la API key).

Si todo eso está bien, sigue con lo que necesita red: que el puerto esté libre, que el tablero
responda y que existan en él todas las `herramientas`.
