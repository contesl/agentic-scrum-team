Disponibilidad y citas en el panel de la psicóloga.

## Contexto y objetivo
PsicoCMS es la herramienta de trabajo de una psicóloga independiente. Esta funcionalidad le permite definir cuándo atiende (online y presencial) y gestionar sus citas desde su panel privado, sin que dos citas se pisen. Es la primera pieza del recorrido "un paciente reserva y la psicóloga lo ve": la disponibilidad que se configura aquí es la que después usará el formulario público de reservas.

La usuaria es una sola persona (la psicóloga), no experta en informática. Todo el panel está bajo `/panel-psicologa` y requiere haber iniciado sesión en `/acceso-psicologa`. Los datos de configuración, citas y vacaciones ya existen en la base de la versión anterior de la aplicación y deben respetarse.

## Historia 1 (P1): configurar la disponibilidad semanal
Como psicóloga, quiero definir la duración de mis sesiones, mi descanso entre sesiones, mis horarios de mañana y tarde y qué huecos de la semana ofrezco, para que solo se puedan agendar citas cuando realmente atiendo.

- Duración de la sesión, por separado para online y presencial: entre 15 y 240 minutos.
- Descanso entre sesiones, por separado para online y presencial: se puede activar o desactivar, y su duración va de 0 a 120 minutos.
- Dos turnos de atención, comunes a ambas modalidades: mañana (apertura y cierre) y tarde (apertura y cierre). En cada turno el cierre es posterior a la apertura, y la apertura de la tarde es posterior al cierre de la mañana.
- Con esos datos se muestra una rejilla semanal de lunes a domingo, separada por modalidad, con todos los huecos posibles de cada turno. Los huecos empiezan en la apertura y avanzan de a "duración + descanso" (si el descanso está activo); un hueco solo aparece si la sesión completa termina antes o justo en el cierre del turno.
- La psicóloga marca o desmarca cada hueco con un clic y guarda. Solo los huecos marcados quedan disponibles.
- Si cambia la duración o el descanso de una modalidad, se le avisa claramente de que debe revisar y volver a marcar sus huecos de esa modalidad.
- También configura cuántos días hacia adelante se pueden reservar citas (entre 7 y 365; por defecto 60).

Ejemplos obligatorios (turno de mañana de 9:00 a 14:00):
- Online, 50 minutos + 10 de descanso activo → huecos 9:00, 10:00, 11:00, 12:00, 13:00.
- Presencial, 50 minutos sin descanso → huecos 9:00, 9:50, 10:40, 11:30, 12:20, 13:10.

## Historia 2 (P2): vacaciones
Como psicóloga, quiero poder parar la agenda cuando no atiendo.

- Modo vacaciones: un interruptor que se activa o desactiva, con un mensaje opcional (máximo 500 caracteres) para mostrar a los pacientes. Mientras está activo no se ofrecen huecos para reservar.
- Periodos de vacaciones: puede agregar tantos como quiera (fecha de inicio y fecha de fin, con selector de fecha; el inicio no puede ser posterior al fin) y borrarlos. Los días dentro de un periodo no ofrecen huecos.
- El panel de "Modo vacaciones" y el de "Periodos de vacaciones" se muestran uno al lado del otro (uno debajo del otro en pantallas pequeñas).
- ¿El modo vacaciones también impide que la psicóloga cree citas a mano en el panel, o solo detiene las reservas de pacientes? [NEEDS CLARIFICATION]

## Historia 3 (P1): gestionar las citas
Como psicóloga, quiero ver, crear, editar y eliminar mis citas, para llevar mi agenda en un solo lugar.

- Listado paginado de citas con filtros por rango de fechas, estado y modalidad. Cada fila muestra fecha, hora de inicio y fin, nombre, teléfono, modalidad y estado. Si no hay citas, se muestra un mensaje amable ("empty state").
- Crear una cita a mano (por ejemplo, acordada por teléfono): nombre (obligatorio), teléfono (obligatorio), email (opcional), modalidad, día y hora, motivo (opcional) y notas internas (opcional). La cita queda registrada como creada desde el panel.
- La hora de inicio solo puede elegirse entre los huecos disponibles de esa modalidad y ese día: huecos marcados en la disponibilidad semanal, en el futuro, fuera de periodos de vacaciones y que no se solapen con otra cita.
- La hora de fin no se elige: es el inicio más la duración de la sesión de esa modalidad.
- ¿En qué estado queda una cita creada a mano: "pendiente" o "confirmada"? [NEEDS CLARIFICATION]
- Editar una cita: se pueden cambiar sus datos, estado y horario. Si cambia el día, la hora o la modalidad, se aplican las mismas reglas que al crearla (sin contar la propia cita como solape). Si solo cambian el estado, las notas u otros datos que no son el horario, no se vuelve a validar el horario; así se pueden marcar como "realizada" o "no asistió" citas ya pasadas.
- Estados posibles: pendiente, confirmada, cancelada, realizada, no asistió.
- Eliminar una cita: se pide confirmación en una ventana con el estilo del panel; la cita pasa a "cancelada", deja de aparecer en el listado y su horario queda libre.
- ¿Qué pasa con las citas ya agendadas que quedan fuera de la disponibilidad o dentro de un periodo de vacaciones cuando la psicóloga cambia su configuración? [NEEDS CLARIFICATION]
- En esta funcionalidad la cita guarda nombre y teléfono tal como se escriben; vincularla con una ficha de paciente y unificar el formato del teléfono corresponde a la funcionalidad de pacientes.

## Regla de solapamiento (incluye el descanso)
- Una cita ocupa la agenda desde su inicio hasta su fin más el descanso configurado para su modalidad, si está activo.
- Dos citas se solapan si esos intervalos ocupados se cruzan, sin importar la modalidad (la psicóloga no puede atender dos sesiones a la vez).
- Las citas canceladas o eliminadas no ocupan la agenda.
- Esta regla vale también para las citas que ya existen en la base: aunque su hora de fin guardada no incluya el descanso, el descanso se suma al calcular el solape.
- Ejemplo: online 50 minutos + 10 de descanso; existe una cita a las 9:00 (ocupa hasta las 10:00). Una cita nueva a las 9:30 se rechaza; una a las 10:00 se acepta.

## Reglas generales
- Toda acción muestra un mensaje claro de confirmación o de error, en español.
- Panel responsive y sencillo de usar.
- Los datos que ya existen en la base (configuración, citas, periodos) se leen y se respetan.

## Fuera de alcance
- Login con la cuenta de la versión anterior (email + teléfono + contraseña): se usa un usuario de desarrollo con el acceso estándar.
- Ficha de paciente, buscador de pacientes y alta automática de pacientes (funcionalidad de pacientes).
- Formulario público de reservas (funcionalidad de reservas).
- Calendario visual tipo Google Calendar.
- Aviso por email de nuevas citas.
- Layout definitivo del panel, menú completo e inicio con estadísticas.
- Historias clínicas, blog, preguntas frecuentes, temas, PDF, apariencia del panel y funcionalidades activables.
