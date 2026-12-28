# Investigación: batería de ataques

| # | Decisión | Razón | Descartado |
|---|---|---|---|
| D1 | Ejecutar en procesos del propio comando (servidores en hilos, carpeta temporal) | Sin puertos ni procesos que queden; mismo código que las corridas | Lanzar `equipo levantar` en otra carpeta: más lento y deja procesos si se interrumpe |
| D2 | Un agente real con el proveedor falso para los ataques A2A y de topes | Es el sistema real y no usa modelo | Simular el servidor A2A |
| D3 | `regla` entra al hash solo si no es nula | No invalida el historial viejo; detecta quitar o agregar el campo | Reescribir las entradas viejas (prohibido por la decisión 5) |
| D4 | Código por categoría, no por mensaje | Estable aunque cambie la redacción | Un código por cada `raise` |
| D5 | Los controles blandos se listan sin ejecutar | Sin modelo no se pueden probar | Simularlos con guiones |
| D6 | El rechazo del SDK (tipos, herramienta inexistente) se cuenta aparte | No hay entrada que mostrar y no se agregan herramientas (decisión 4) | Envolver el servidor MCP para registrarlos: cambia el protocolo |

## Hallazgos de la revisión previa

Ver la tabla de la spec. Hipótesis a demostrar con la batería: la solo lectura de la retrospectiva se apoya en el encabezado `X-Ceremonia` que declara quien llama; y el texto de un agente con secuencias de control de terminal se guarda tal cual.
