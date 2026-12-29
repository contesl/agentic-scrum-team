# Seguridad · Security

[Español](#español) · [English](#english)

## Español

### Cómo reportar un problema

Si encontrás una vulnerabilidad, usá **Report a vulnerability** en la pestaña Security del
repositorio si está disponible. Si no, abrí un issue sin detalles que permitan explotarla y pedí
un canal privado. No incluyas claves, datos personales ni pasos de explotación en un issue público.

### Alcance

Es un proyecto de aprendizaje que corre en una sola computadora: el tablero y los agentes escuchan
solo en `127.0.0.1`. Los riesgos conocidos y su tratamiento están en
[`docs/registro-de-riesgos.md`](docs/registro-de-riesgos.md).

### Si pasa un incidente

1. Detené el equipo: `uv run python -m equipo detener`.
2. Si una clave quedó expuesta, revocala en el panel del proveedor y reemplazala en `.env`.
3. Guardá la carpeta de la cadena (`actas/<id>`) y los logs (`logs/`): son la evidencia.
4. Registrá el problema y su corrección en `docs/registro-de-riesgos.md`.

## English

### How to report a problem

If you find a vulnerability, use **Report a vulnerability** in the repository's Security tab if it
is available. If not, open an issue without details that would allow it to be exploited and ask for
a private channel. Do not include keys, personal data or exploitation steps in a public issue.

### Scope

This is a learning project that runs on a single computer: the board and the agents listen only on
`127.0.0.1`. The known risks and their treatment are in
[`docs/registro-de-riesgos.en.md`](docs/registro-de-riesgos.en.md).

### If an incident happens

1. Stop the team: `uv run python -m equipo detener`.
2. If a key was exposed, revoke it in the provider's panel and replace it in `.env`.
3. Keep the chain folder (`actas/<id>`) and the logs (`logs/`): they are the evidence.
4. Record the problem and its correction in `docs/registro-de-riesgos.en.md`.
