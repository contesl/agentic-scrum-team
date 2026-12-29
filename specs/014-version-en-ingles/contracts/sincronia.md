# Contrato: prueba de sincronía (`tests/test_sincronia_en.py`)

Para cada par `(original, traduccion)`:

1. **Títulos**: la lista de niveles (`#`, `##`…) es igual y en el mismo orden. Falla con
   `«<doc>»: el título N del original es de nivel X y el de la traducción de nivel Y`.
2. **Tablas**: igual cantidad de tablas y de filas por tabla.
3. **Enlaces**: el conjunto de enlaces relativos (sin ancla ni `.en`) es igual; además, todo
   enlace de la traducción a un documento que tiene traducción apunta a la versión en inglés.
4. **Glosario**: por cada término con «en títulos = sí» cuyo texto español aparece en un título
   del original, el título correspondiente de la traducción contiene el término en inglés.
5. **Control negativo**: una prueba agrega una sección solo en un lado (en memoria) y verifica
   que la comparación falla.
6. **Lenguaje de autoevaluación y sala limpia**: los archivos en inglés no contienen «complies»,
   «certified», «compliant» ni términos de dominio vetados por las pruebas de sala limpia.
7. **Números**: los dos README dicen lo mismo que `contar_pruebas.py` / `contar_ataques.py`
   (`--comprobar` en cero).
