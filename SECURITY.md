# Seguridad

## Cómo reportar un problema

Si encontrás una vulnerabilidad, usá **Report a vulnerability** en la pestaña Security del
repositorio si está disponible. Si no, abrí un issue sin detalles que permitan explotarla y pedí
un canal privado. No incluyas claves, datos personales ni pasos de explotación en un issue público.

## Alcance

Es un proyecto de aprendizaje que corre en una sola computadora: el tablero y los agentes escuchan
solo en `127.0.0.1`. Los riesgos conocidos y su tratamiento están en
[`docs/registro-de-riesgos.md`](docs/registro-de-riesgos.md).

## Si pasa un incidente

1. Detené el equipo: `uv run python -m equipo detener`.
2. Si una clave quedó expuesta, revocala en el panel del proveedor y reemplazala en `.env`.
3. Guardá la carpeta de la cadena (`actas/<id>`) y los logs (`logs/`): son la evidencia.
4. Registrá el problema y su corrección en `docs/registro-de-riesgos.md`.
