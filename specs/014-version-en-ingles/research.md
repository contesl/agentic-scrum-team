# Research: Versión en inglés

## R1 — Ubicación de los archivos en inglés
- **Decision**: sufijo `.en` al lado del original (`docs/x.en.md`, `README.en.md`).
- **Rationale**: enlaces relativos idénticos; la sincronía se compara par a par; GitHub resuelve
  `README.en.md` sin configuración.
- **Alternatives**: `docs/en/` (reescribe rutas, dos árboles); ramas o repos aparte (se desfasan).

## R2 — Cómo detectar el desfase
- **Decision**: comparar estructura, no texto: títulos (nivel y orden), filas por tabla, enlaces a
  archivos del repo.
- **Rationale**: es lo que el español puede cambiar sin que nadie lo note; no exige traducir
  automáticamente ni usar modelo.
- **Alternatives**: comparar hashes o fechas (ruidoso); traducción automática de control (cuota).

## R3 — Números sin escribir a mano
- **Decision**: ampliar los scripts de conteo existentes a los archivos en inglés, con las frases
  en inglés armadas dentro del script.
- **Rationale**: FR-014 prohíbe tocar código fuera de pruebas y scripts de conteo.
- **Alternatives**: añadir frase en inglés a `validacion/bateria.py` (rompe FR-014).

## R4 — `SECURITY.md`
- **Decision**: un archivo con dos secciones (English, Español).
- **Rationale**: GitHub muestra uno solo.

## R5 — Glosario
- **Decision**: `docs/glosario-en.md`, tabla es → en con una columna «en títulos» sí/no; fijo desde
  el principio y leído por la prueba. Términos propuestos: acta → minutes; tablero → board; cadena →
  chain; compuerta → gate; sala limpia → clean room; agenda → agenda; retrospectiva → retrospective;
  backlog, Sprint Planning, Definition of Ready, story points: sin traducir; autoevaluación →
  self-assessment; mapeo → mapping; registro de riesgos → risk register.
- **Rationale**: consistencia y revisión rápida.

## R6 — Lenguaje de autoevaluación
- **Decision**: prohibir «complies», «compliance with», «compliant», «certified», «certification of»
  afirmativos en los textos en inglés; usar «mapped to», «self-assessment».
