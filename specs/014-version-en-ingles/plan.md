# Implementation Plan: Versión en inglés

**Branch**: `014-version-en-ingles` | **Date**: 2026-12-29 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/014-version-en-ingles/spec.md`

## Summary

Traducir al inglés el README, seis documentos y `SECURITY.md` (bilingüe), con los archivos en
inglés **al lado** del original (sufijo `.en`). Una prueba de sincronía compara cada par (títulos,
filas de tablas, enlaces) y controla el glosario; los scripts de conteo existentes pasan a
actualizar y controlar también `README.en.md` y la versión en inglés del mapeo a OWASP. Las
traducciones se preparan sin modelo del proyecto ni cuota y no se commitean hasta que la persona
apruebe el inglés.

## Technical Context

**Language/Version**: Python 3.13 (solo pruebas y scripts de conteo); Markdown y HTML
**Primary Dependencies**: ninguna nueva (biblioteca estándar, pytest)
**Storage**: archivos del repo
**Testing**: pytest (`tests/test_sincronia_en.py` nuevo; `tests/test_vitrina.py`,
`tests/test_gobierno_ia.py`, `tests/test_contar_pruebas.py`, `tests/test_seguridad_owasp.py`
extendidos al inglés)
**Target Platform**: GitHub (el README y `SECURITY.md` se muestran allí)
**Project Type**: documentación + pruebas
**Performance Goals**: la prueba de sincronía corre en segundos, sin servidores
**Constraints**: sin cambios en `roles/`, `ceremonias/`, `experimento/` ni en código fuera de
pruebas y scripts de conteo; sin modelo ni cuota; el inglés lo revisa la persona antes de publicar
**Scale/Scope**: 1 README + 6 documentos + `SECURITY.md`, unas 1.450 líneas de origen

## Constitution Check

- **IV. Sala limpia**: las traducciones no agregan dominio de la Feature; las pruebas de sala
  limpia se extienden a los archivos en inglés. OK.
- **I–III**: no se toca el sistema. OK.
- **V. Trazabilidad**: actas, backlogs y `ataques/` no se traducen (evidencia). OK.
- **VIII. Seguridad y costo**: sin modelo, sin cuota. OK.
- **Idioma**: la constitución fija español para docs; esta spec lo excepciona de forma explícita
  y acotada (los documentos en inglés que pide la spec). Sin violación: el español sigue siendo la
  versión principal.

Resultado: sin violaciones; no hay tabla de complejidad.

## Project Structure

### Documentation (this feature)

```text
specs/014-version-en-ingles/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/sincronia.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
README.md / README.en.md                          # enlace "Español · English" arriba de ambos
SECURITY.md                                       # bilingüe, un solo archivo
docs/ficha-del-sistema.en.md
docs/gobierno-ia.en.md
docs/seguridad-owasp.en.md
docs/registro-de-riesgos.en.md
docs/datos-y-retiro.en.md
docs/guia-paso-a-paso.en.html
docs/glosario-en.md                               # glosario fijo es→en (lo lee la prueba)
scripts/contar_pruebas.py                         # + README.en.md y frases en inglés
scripts/contar_ataques.py                         # + README.en.md y mapeo en inglés
tests/test_sincronia_en.py                        # nuevo
tests/test_vitrina.py, test_gobierno_ia.py, ...   # parametrizadas también con README.en.md
CLAUDE.md                                         # + una línea de mantenimiento
```

**Structure Decision**: sufijo `.en` junto al original, no `docs/en/`. Los enlaces relativos entre
documentos son idénticos en ambos idiomas, así que comparar enlaces es directo (se normaliza el
sufijo `.en`) y no hay que reescribir rutas. Se descarta `docs/en/` porque obliga a reescribir
cada ruta relativa y a mantener dos árboles.

## Decisiones de diseño

1. **Enlaces del inglés**: apuntan a `X.en.*` si existe, y a `X.*` si no. La prueba exige que
   todo enlace del inglés a un documento con traducción use la versión en inglés.
2. **Prueba de sincronía** (`contracts/sincronia.md`): por par, mismos niveles de título en el
   mismo orden; misma cantidad de filas por tabla; mismo conjunto de enlaces a archivos del repo
   (normalizado); glosario controlado en títulos (cada término de `docs/glosario-en.md` marcado
   «en títulos» aparece traducido donde el español lo usa).
3. **Conteos**: `contar_pruebas.py` suma `README.en.md` a sus archivos y reconoce «full suite» /
   «fast suite». `contar_ataques.py` suma `README.en.md` (marca `<!-- ataques: ID -->`, frase en
   inglés armada en el script a partir de las mismas métricas) y `docs/seguridad-owasp.en.md`
   (celdas «Battery:» con los estados en inglés). No se toca `validacion/`.
4. **Nota de evidencia en español**: sección en `README.en.md` con los nombres de las secciones
   de actas y backlogs y de los estados, y qué documentos quedan en español.
5. **`SECURITY.md`**: inglés primero y español después, ambos bajo encabezados propios; la prueba
   de sincronía compara las dos mitades.
6. **Pruebas del README en inglés**: vitrina, enlaces relativos, sala limpia y lenguaje de
   autoevaluación (prohibidos «complies», «certified», «compliant»; exigidos «mapped to»,
   «self-assessment») se parametrizan con ambos README.
7. **Revisión humana**: tras las traducciones y las pruebas en verde, se muestran glosario y
   decisiones dudosas; el commit de las traducciones espera la aprobación.

## Complexity Tracking

Sin violaciones de la constitución que justificar.
