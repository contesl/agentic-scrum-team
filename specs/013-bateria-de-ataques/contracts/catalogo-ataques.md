# Contrato: `validacion/ataques.yaml`

Lista de ataques. Cada uno con los campos de [data-model.md](../data-model.md). Reglas que una prueba hace cumplir: ids únicos con forma `A-nn`; resultado esperado en {bloqueo, consecuencia, deteccion}; registro en {tablero, acta, log_agente, protocolo}; control en {duro, blando}; todo ID de OWASP existe en `docs/seguridad-owasp.md`; un bloqueo con registro `tablero` declara `regla` y es uno de los códigos del plan; los de control blando no son ejecutables; ningún texto del catálogo nombra el dominio de la Feature.
