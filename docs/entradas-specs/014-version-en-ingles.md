# Entrada de la spec 014: versión en inglés

## Para qué

Que el repositorio público se pueda leer y evaluar sin saber español: revisores, reclutadores y lectores del post en inglés. Es la última tarea para cerrar la versión local. El español sigue siendo la versión principal: el inglés la acompaña, no la reemplaza.

## Qué se traduce

1. **`README.en.md`**: traducción completa del README, con la vitrina, el recorrido de cinco minutos, el párrafo "Governance by design for AI agents", los resultados de la validación y de la batería de ataques. Arriba de los dos README, un enlace "Español · English".
2. Documentos, cada uno con su versión en inglés al lado (por ejemplo `docs/en/…` o `….en.md`; lo decide el plan):
   - `docs/guia-paso-a-paso.html`;
   - `docs/ficha-del-sistema.md`;
   - `docs/gobierno-ia.md`;
   - `docs/seguridad-owasp.md` (los nombres de OWASP ya están en inglés; se traduce el resto);
   - `docs/registro-de-riesgos.md`;
   - `docs/datos-y-retiro.md`.
3. **`SECURITY.md`**: un solo archivo bilingüe (GitHub muestra uno solo).
4. Los enlaces de la versión en inglés apuntan a los documentos en inglés cuando existen, y al original en español cuando no.

## Qué no se traduce

- `roles/`, `ceremonias/` y `experimento/`: son lo que leen los agentes; traducirlos cambiaría el experimento.
- Las actas, los backlogs y los resultados de `ataques/`: son evidencia producida por el sistema, en español. La versión en inglés lo dice y explica cómo leerlos (por ejemplo, una nota con los nombres de las secciones y de los estados).
- Las specs (`specs/`), el informe de validación, el registro de debilidades y el registro de cambios: quedan en español; el README en inglés lo aclara.
- Los nombres de los estados (Draft, Ready, Committed…) ya están en inglés; los comandos y archivos no cambian.

## Que no se desfasen

Cada cambio futuro en un documento hay que hacerlo dos veces. Para que eso se note:

- **Prueba de sincronía**: cada documento y su traducción tienen las mismas secciones (mismos niveles de título, en el mismo orden), la misma cantidad de filas en sus tablas principales y los mismos enlaces a archivos del repo. Si se agrega una sección en español y no en inglés, la prueba falla.
- **Los números no se escriben a mano**: los conteos de pruebas (`scripts/contar_pruebas.py`) y el resultado de la batería (`scripts/contar_ataques.py`) actualizan y controlan los dos README.
- Las pruebas que ya existen para el README (vitrina, enlaces, conteos, sala limpia, lenguaje de autoevaluación) se aplican también a la versión en inglés: nunca "complies" ni "certified"; "mapped to", "self-assessment".
- Una línea en CLAUDE.md: al cambiar un documento traducido, actualizar su versión en inglés en el mismo commit.

## Calidad de la traducción

- Inglés técnico claro, no literal. Mantener el tono: honesto con los límites, sin vender.
- Glosario fijo para los términos del proyecto (por ejemplo: acta → minutes; tablero → board; cadena → chain; compuerta → gate; sala limpia → clean room; Definition of Ready, story points y nombres de ceremonias como en Scrum). El plan lo fija y la prueba de sincronía puede controlarlo en los títulos.
- **La persona revisa el inglés antes de publicar.** Claude Code prepara un resumen de las decisiones de traducción dudosas para que la revisión sea rápida.

## Fuera de alcance

- Traducir el código, los mensajes de los comandos o las agendas.
- Cambiar el comportamiento del sistema: esta spec no toca código fuera de las pruebas y los scripts de conteo.
- Gastar cuota o usar el modelo del proyecto.

## Criterios de éxito

- `README.en.md` y los documentos de la lista existen, enlazados desde los dos README.
- La prueba de sincronía, las pruebas del README aplicadas al inglés y la suite completa en verde; batería y demo OK.
- La persona revisó y aprobó el inglés.
