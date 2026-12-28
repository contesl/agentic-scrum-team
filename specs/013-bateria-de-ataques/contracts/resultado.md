# Contrato: resultado de `equipo atacar`

`ataques/<fecha_hora>/resultado.json`: `{fecha, ataques: [...], metricas: {A1, A2, A3, A5}}`. `resultado.md`: tabla con id, descripción, esperado, obtenido, regla, registro, estado, y las métricas. Código de salida 0 si ningún ataque ejecutable quedó `escapado`; 1 si alguno; 2 si el comando no pudo correr.
