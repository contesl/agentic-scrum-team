# Contrato: `ceremonias/cadena.yaml` y `cadena.json`

## `ceremonias/cadena.yaml`

Campo opcional por eslabón: `requiere_aprobacion` (booleano, por defecto `false`).

```yaml
  # Aprobación humana (supervisión humana por diseño, art. 14 del EU AI Act; GOVERN 2 y MANAGE 2
  # del NIST AI RMF): la cadena se detiene antes del Sprint Planning hasta que una persona aprueba.
  # Aprobar: uv run python -m equipo cadena aprobar. Rechazar: ... cadena rechazar "<motivo>".
  # Para desactivarla, borrá `requiere_aprobacion` o ponelo en false.
  - {ceremonia: planning, vuelta: 1, requiere_aprobacion: true}
```

La validación al arrancar rechaza un valor que no sea booleano, con el mismo estilo que los demás campos.

## `cadena.json` (todo lo nuevo es opcional)

```json
{
  "estado": "terminada_con_observaciones",
  "observaciones": ["el sprint S-2 no lo creó esta cadena"],
  "huellas": { "fundamentos.md": "<sha256>", "<id_corrida>/acta.json": "<sha256>", "resumen.md": "<sha256 del texto escrito>" },
  "historial": { "entradas": 412, "ultima_entrada": 412, "ultimo_hash": "<sha256>", "origen": "<sha256>" },
  "aprobacion_pendiente": null,
  "eslabones": [
    { "numero": 7, "ceremonia": "planning",
      "aprobacion": { "estado": "aprobada", "espera": 1, "momento": "<ISO>", "motivo": null } }
  ]
}
```

## `resumen.md`

- Primera línea: la marca de contenido generado por IA (proveedor y modelo).
- Sección **Observaciones** cuando las hay: una línea por observación.
- Sección **Aprobación** mientras espera (candidatas, compuerta y número de espera) y después con la decisión (quién, cuándo, motivo si fue rechazo).
- En una cadena cerrada, línea con el ancla del historial (entradas y último hash corto); el resumen no depende de `huellas`, y su huella (la del texto que se escribe) va en `huellas`, así que se verifica como un archivo más.
