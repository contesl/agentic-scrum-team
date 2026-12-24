# Ficha del sistema

Versión 1.0, 24/12/2026. Describe esta implementación tal como está en el repositorio. Es la
documentación técnica de referencia para el mapeo de gobierno de IA (`docs/gobierno-ia.md`).

## Finalidad

Un equipo Scrum de seis agentes de IA prepara un sprint a partir de una Feature: escribe user
stories, las prioriza, las refina hasta el Definition of Ready y arma el Sprint Planning. Es un
proyecto de aprendizaje y de investigación sobre cómo se comporta y cómo se mide un equipo de
agentes. Llega hasta el Sprint Planning: no ejecuta el sprint ni escribe código del producto.

## Usos fuera de alcance

El sistema no está diseñado ni probado para:

- Tomar o recomendar decisiones sobre personas: asignar trabajo a personas, evaluarlas, medir su
  desempeño, seleccionarlas.
- Procesar datos personales reales o datos de clientes.
- Interactuar con personas ajenas al equipo, ni generar contenido para publicar sin revisión.
- Cualquier práctica prohibida por el artículo 5 del EU AI Act (manipulación, explotación de
  vulnerabilidades, puntuación social y las demás de ese artículo).

## Componentes

| Componente | Qué es | Dónde |
|---|---|---|
| Seis agentes | Scrum Master, Product Owner, Tech Architect, Quality Engineer, Dev Ana y Dev Bruno; un mismo programa con configuración por rol | `config/equipo.yaml`, `roles/` |
| Programa de agente | Servidor A2A y bucle con el modelo y las herramientas | `agente/` |
| Tablero | Servidor MCP sobre SQLite; impone estados y permisos por rol | `tablero/` |
| Motor de ceremonias | Sigue las agendas YAML, la compuerta y la cadena | `ceremonia/`, `ceremonias/` |
| Medición | Métricas calculadas solo desde las actas | `validacion/` |

## Modelos

El modelo se elige en `.env` y queda registrado en cada acta. Ningún paso del sistema activa
facturación.

| Proveedor | Para qué | Costo |
|---|---|---|
| `falso` | Pruebas y demo: respuestas escritas de antemano | Ninguno |
| `ollama` | Modelo local, sin enviar datos afuera | Ninguno |
| `compatible` | Cualquier servicio con la API de OpenAI; por defecto Gemini en su plan gratuito | Ninguno en el plan gratuito |
| `claude` | API de Anthropic | Pago |

Los resultados publicados (`docs/informe-validacion.md`) se obtuvieron con un único modelo,
`gemini-3.5-flash-lite`, en su plan gratuito.

## Instrucciones de uso

1. Instalar y probar sin clave: `uv sync` y `uv run python scripts/demo_sin_clave.py`.
2. Configurar el modelo en `.env` a partir de `.env.example`.
3. Cargar la Feature, levantar el equipo y correr la cadena (pasos en el `README.md`).
4. Leer el resumen y las actas de la cadena y medirla con `equipo medir`.
5. Ante un resultado inesperado: detener con `equipo detener` o descartar la cadena con
   `equipo cadena descartar`.

## Supervisión humana

Esquema *human in the lead*: la persona escribe la Feature y los requerimientos, decide cuándo
correr, lee actas y métricas y corrige instrucciones y agendas. Es responsable del resultado.
Puede detener o descartar una cadena en cualquier momento. Dentro de las ceremonias los agentes
deciden solos, acotados por permisos por rol, transiciones de estado, la compuerta del Scrum
Master y la capacity. Hoy no hay aprobaciones humanas intermedias: está en el trabajo previsto.

## Exactitud y límites conocidos

- Validado con cinco corridas de un solo modelo; algunas métricas oscilan entre corridas por
  variación del modelo.
- Una cadena puede terminar como "terminada" con un resultado que no cuadra (falla silenciosa,
  vista en una prueba de escala propia).
- La clave de cada agente vive en el entorno de su proceso durante la corrida: otro programa del mismo usuario, en la misma computadora, podría leerla (riesgo residual de R-03).
- Los riesgos y su tratamiento están en `docs/registro-de-riesgos.md`.

## Sesgo y equidad

El sistema no procesa datos de personas ni decide sobre ellas, así que hoy no se evalúa sesgo
sobre grupos de personas. Sí se observa la homogeneización entre agentes (por ejemplo, si los dos
Devs convergen siempre a la misma estimación) con la métrica de segunda ronda del planning poker.
Si el sistema pasara a tocar datos o decisiones sobre personas, la evaluación de sesgo se vuelve
obligatoria antes de usarlo.

## Lo que tiene que saber quien lo opera

- Los agentes son modelos probabilísticos: con la misma entrada pueden decidir distinto.
- Lo que el equipo produce son borradores para revisar, no decisiones finales.
- Las actas muestran quién dijo qué y qué cambió en el tablero: son el punto de partida para
  revisar.
- Los datos que se cargan viajan al proveedor del modelo elegido (ver `docs/datos-y-retiro.md`).

## Calidad del desarrollo

Spec-Driven Development con Spec Kit: cada cambio parte de una especificación, sigue el ciclo
specify, clarify, plan, tasks, analyze e implement, y se verifica contra una constitución con
principios versionados (`.specify/memory/constitution.md`). Cada cambio pasa por el CI en una
máquina Windows limpia (`.github/workflows/ci.yml`).

## Fuera de alcance de este documento

La clasificación de un uso concreto, la revisión legal y las obligaciones de quien despliega el
sistema dependen de cada organización y no se tratan aquí.
