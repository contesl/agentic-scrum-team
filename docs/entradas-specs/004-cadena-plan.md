# Decisiones técnicas para el plan de la spec 004 (cadena completa)

Usar junto con la constitución (1.1.0), la spec y lo construido en la spec 003. Donde algo no esté decidido acá, el plan lo decide y lo justifica en research.md.

## Reutilizar el motor de la spec 003
- Las ceremonias nuevas son **agendas nuevas** (`ceremonias/fundamentos.yaml`, `story-writing.yaml`, `prioritization.yaml`, `planning.yaml`) que corre el mismo motor. El Refinement usa la agenda que ya existe.
- Story Writing #1 y #2 usan la **misma agenda**; la segunda vuelta se distingue por el contexto que reciben los turnos (los criterios del DoR faltantes). Lo mismo Prioritization #1 y #2.
- Se agregan al motor solo los tipos de paso y de contexto que falten. Todo lo nuevo, en el paquete `ceremonia/`. Sin dependencias nuevas.

## Contexto de los turnos (lo garantiza el código, no el modelo)
- Cada agenda declara qué **contexto** reciben sus turnos, y el motor lo arma leyendo el tablero y la carpeta de la cadena: la Feature, el documento de fundamentos, el backlog con estado y prioridad, los criterios del DoR faltantes por story (para la segunda vuelta), y el sprint con su capacity y lo comprometido.
- Es la forma de aplicar "el turno trae lo que necesita" (registro de debilidades D1 y D3) sin depender de que el modelo lo busque.
- Hay un límite de tamaño para el contexto de un turno (configurable). Si el documento de fundamentos lo supera, se recorta con aviso, para cuidar la cuota.

## Paso 0: el documento de fundamentos
- Un tipo de paso nuevo, **documento**: el responsable (TA) responde con el documento completo; el motor lo guarda en `actas/<id_cadena>/fundamentos.md` (con el mismo enmascarado de secretos que el acta) y lo pone en el contexto de los eslabones siguientes.
- El archivo de requerimientos técnicos dados se copia a la carpeta de la cadena y es parte del contexto del paso 0.

## La cadena
- `ceremonias/cadena.yaml`: lista ordenada de eslabones (agenda y vuelta), la compuerta (porcentaje) y los parámetros (máximos de stories, capacity, duración del sprint). Se valida al arrancar el SM, como las agendas.
- La cadena corre **dentro del proceso del SM**, en segundo plano, igual que una ceremonia: el comando la dispara y muestra el avance leyendo el acta de la cadena.
- **Estado persistente** en `actas/<id_cadena>/cadena.json`: qué eslabón va, cómo terminó cada uno, los tramos (inicio, corte, continuación) y el motivo de cada corte. Se escribe después de cada eslabón con la misma escritura atómica de la spec 003 (con los reintentos para Windows).
- Comando: `equipo cadena iniciar --requerimientos <archivo>`, `equipo cadena continuar`, `equipo cadena descartar` y `equipo cadena --detener`. La Feature se carga antes con `tablero.admin cargar-feature`.
- Si el SM se cierra de golpe, al arrancar marca la cadena como cortada (igual que hace con las actas en curso).

## Compuerta y Sprint Planning
- La **compuerta** la calcula el motor desde el tablero (nunca desde lo que dicen los agentes): stories no Dropped en Ready sobre el total. El resultado (cumplida o no, porcentaje, qué falta) va al contexto del Planning y al acta.
- El Planning usa las herramientas que ya tiene el tablero: el SM crea el sprint con la capacity de `cadena.yaml`; el Dev Team asigna stories al sprint y las pasa a Committed; el sprint goal se registra en el sprint. **Verificar en el contrato del tablero (spec 001) qué rol puede registrar el sprint goal** y ajustar la agenda a eso, sin cambiar las reglas del tablero.
- Al cerrar el Planning, el motor verifica en el tablero que lo comprometido no supere la capacity y lo deja en el acta.

## Acta de la cadena
- `actas/<id_cadena>/`: una subcarpeta por eslabón con su acta (formato de la spec 003), `fundamentos.md`, los requerimientos dados, `cadena.json` y `resumen.md`.
- El resumen incluye la **evolución del backlog**: después de cada eslabón, el motor guarda la cantidad de stories por estado (del tablero) y el resumen muestra la tabla.
- Proveedor y modelo de cada tramo (la constitución pide un único proveedor y modelo por corrida del experimento: si cambian entre tramos, el resumen lo marca).

## Cuota del plan gratuito
- El plan estima los pedidos al modelo de cada eslabón y de la cadena completa con los máximos por defecto, y lo documenta en el quickstart. Con 500 pedidos por día (gemini-3.5-flash-lite), la cadena probablemente lleve dos días: la continuación es parte central, no un extra.
- Revisar los límites de turnos del Refinement dentro de la cadena (con hasta 4 stories, los 60 turnos de la agenda de la spec 003 no alcanzan): que `cadena.yaml` pueda ajustar los límites de cada eslabón.

## Conocimiento de los roles
- Documentos breves por rol para cada ceremonia nueva, como el del Refinement. Verificar que cada rol siga debajo de `MAX_CARACTERES_CONOCIMIENTO` (12000); si no entra, achicar los textos antes que subir el límite (todo va en cada pedido).

## Tests (principio VI, nivel a)
- Con el modelo falso. Por capa: validación de `cadena.yaml` y de las agendas nuevas; armado del contexto de cada tipo; paso documento; compuerta (cumplida, no cumplida, sin candidatas); estado y continuación de la cadena (cortes en distintos eslabones, eslabón a medias, descartar); acta de la cadena; punta a punta de la cadena completa con los seis agentes y guiones (pocas stories).
- Los tests de las specs 001 a 003 siguen en verde. La suite ya tarda unos 9 minutos: si este plan la alarga mucho, proponer en research cómo separar los tests lentos (los que levantan servidores) de los rápidos, sin cambiar los existentes.

## Prueba final (la corre el usuario)
- Script `scripts/recorrido_cadena.py`: guarda una copia del tablero, lo reinicia, carga una Feature de prueba propia (no la del experimento) y un archivo de requerimientos técnicos de prueba, dispara la cadena con máximos chicos (por ejemplo, 2 stories) y muestra el avance. Si la cadena se corta por cuota, el script dice cómo continuarla (`--continuar`).
- Al final, el resumen comprueba: actas de todos los eslabones, documento de fundamentos, compuerta evaluada, sprint creado con sprint goal, comprometido ≤ capacity, y sin secretos.
- Con Gemini (gemini-3.5-flash-lite). Claude Code no la ejecuta.
