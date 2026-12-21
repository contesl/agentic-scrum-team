# Contrato: archivos de configuración

Ambos en UTF-8, leídos con PyYAML (`yaml.safe_load`). Sin secretos.

## `config/sistema.yaml`

Archivo único de puertos del sistema (constitución, Restricciones técnicas). En esta spec solo
se usa la sección `tablero`; la spec 002 agrega los agentes.

```yaml
tablero:
  host: 127.0.0.1
  puerto: 8100
  base_datos: datos/tablero.db
  copias: datos/copias
```

Validación al arrancar: `host` y `puerto` presentes, `puerto` entero entre 1024 y 65535. Si
falta algo, el servidor no arranca y dice qué falta.

## `config/equipo.yaml`

```yaml
agentes:
  - id: sm
    nombre: Scrum Master
    rol: SM
  - id: po
    nombre: Product Owner
    rol: PO
  - id: ta
    nombre: Tech Architect
    rol: TA
  - id: qe
    nombre: Quality Engineer
    rol: QE
  - id: dev-ana
    nombre: Dev Ana
    rol: Dev
  - id: dev-bruno
    nombre: Dev Bruno
    rol: Dev
```

Validación al arrancar: `id` únicos; `rol` en {PO, SM, TA, QE, Dev}. El id `usuario` está
reservado para los comandos de administración.
