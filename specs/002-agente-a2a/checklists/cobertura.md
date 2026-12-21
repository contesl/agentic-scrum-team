# Cobertura de la spec 002

Qué test cubre cada requisito, criterio de éxito y edge case de [spec.md](../spec.md) (tarea T065).
Todos usan el modelo falso o la red simulada.

Archivos, en `tests/`:

| Sigla | Archivo |
|---|---|
| A2A | `test_agente_a2a.py` (punta a punta por HTTP) |
| CFG | `test_agente_configuracion.py` |
| ENV | `test_agente_entorno.py` |
| BUC | `test_bucle.py` |
| EQU | `test_equipo.py` (procesos reales) |
| HER | `test_herramientas.py` |
| PRO | `test_proveedores.py` |
| REG | `test_registro.py` |

## Requisitos funcionales

| FR | Tests |
|---|---|
| FR-001 Un solo programa; roles y agentes por configuración | CFG `test_los_seis_agentes_cargan`, `test_septimo_agente_solo_con_configuracion` |
| FR-002 Carpeta de cada rol | CFG `test_falta_la_carpeta_del_rol`, `test_archivo_obligatorio_faltante_o_vacio`, `test_conocimiento_puede_faltar` |
| FR-003 Rol compartido, personalidad propia | CFG `test_ana_y_bruno_comparten_rol_y_difieren_en_personalidad`, `test_configuracion_real` |
| FR-004 Validación al arrancar | CFG `test_dato_*`, `test_puerto_*`, `test_varios_problemas_juntos`, `test_arranque_*`; ENV `test_errores_nombran_la_variable` |
| FR-005 Solo su conocimiento | CFG `test_orden_de_las_instrucciones`; BUC `test_responde_con_el_texto_del_modelo` |
| FR-006 Configuración de los cinco roles, sala limpia | CFG `test_configuracion_real`, `test_sala_limpia` |
| FR-007 Herramientas de cada rol | CFG `test_configuracion_real`, `test_las_herramientas_reales_existen_en_el_tablero` |
| FR-008 Comando por agente, proceso propio | CFG `test_arranque_correcto`, `test_id_desconocido_lista_los_validos`; EQU `test_levantar_un_subconjunto_y_detener_desde_otra_terminal` |
| FR-009 Puertos en un único archivo | CFG `test_puerto_de_agente_invalido`, `test_puerto_repetido`, `test_falta_una_seccion_de_sistema_yaml` |
| FR-010 Agent Card | A2A `test_agent_card` |
| FR-011 Mensaje y respuesta de texto, en español | A2A `test_mensaje_y_respuesta`; CFG `test_configuracion_real` (las instrucciones piden español) |
| FR-012 Errores claros sin detenerse | A2A `test_mensaje_invalido`, `test_pedido_mal_formado`, `test_error_interno_no_muestra_el_detalle` |
| FR-013 Memoria por conversación | BUC `test_recuerda_la_conversacion_y_no_mezcla_otras`; A2A `test_recuerda_por_conversacion` |
| FR-014 Conversaciones a la vez, mensajes en orden | BUC `test_una_conversacion_se_procesa_de_a_un_mensaje_y_en_orden`, `test_conversaciones_distintas_se_procesan_a_la_vez`; A2A `test_consulta_de_ida_y_vuelta_sin_bloquearse` |
| FR-015 Solo las herramientas listadas, solo por MCP | HER `test_se_ofrecen_las_de_agente_yaml_sin_cambios`; BUC `test_herramienta_no_ofrecida`; CFG `test_los_agentes_no_acceden_al_almacen_del_tablero` |
| FR-016 Identidad fija | HER `test_la_identidad_no_la_elige_el_modelo`; A2A `test_un_mensaje_no_cambia_identidad_ni_herramientas` |
| FR-017 Rechazo sin modificar | HER `test_el_rechazo_llega_sin_modificar`; A2A `test_un_rechazo_no_detiene_al_agente` |
| FR-018 El tablero manda | HER `test_el_tablero_manda_aunque_agente_yaml_permita` |
| FR-019 Tablero caído y de vuelta | HER `test_tablero_caido_y_de_vuelta` |
| FR-020 Una consulta por agente listado | HER `test_una_consulta_por_agente_consultable`, `test_solo_se_consulta_a_los_listados`, `test_descripcion_y_esquema_de_una_consulta` |
| FR-021 Consulta por A2A, con remitente | HER `test_consulta_con_respuesta`; A2A `test_un_agente_consulta_a_otro` |
| FR-022 Profundidad máxima | HER `test_limite_de_profundidad`; A2A `test_la_cadena_se_corta_en_la_profundidad_maxima` |
| FR-023 Consultado que no responde | HER `test_consulta_a_un_agente_no_levantado`, `test_consulta_que_no_responde_a_tiempo`, `test_consulta_que_devuelve_un_error`; A2A `test_consultado_no_levantado` |
| FR-024 Ceremonia validada | A2A `test_ceremonia_mal_formada`, `test_mensaje_invalido` |
| FR-025 Ceremonia propagada, no la elige el modelo | HER `test_la_ceremonia_sale_como_encabezado`; A2A `test_la_ceremonia_llega_a_toda_la_cadena`, `test_sin_ceremonia_no_se_hereda_la_anterior`, `test_dos_ceremonias_a_la_vez`, `test_la_ceremonia_no_la_elige_el_modelo` |
| FR-026 Proveedor en `.env` | PRO `test_el_proveedor_se_elige_en_env`, `test_guion_yaml_con_varios_agentes`; ENV `test_valores_*` |
| FR-027 Proveedor falso repetible | PRO `test_falso_*`; A2A `test_mismo_mensaje_mismas_llamadas_y_respuesta` |
| FR-028 Opciones de Ollama | PRO `test_ollama_pedido`; ENV `test_valores_por_defecto` |
| FR-028a Proveedor compatible con OpenAI | ENV `test_valores_por_defecto_con_compatible`, `test_url_compatible_con_o_sin_barra_final`, `test_errores_nombran_la_variable`; PRO `test_compatible_*`; A2A `test_proveedor_compatible` |
| FR-029 Límites de llamadas y de tokens | BUC `test_justo_el_maximo_no_corta`, `test_una_llamada_de_mas_corta`, `test_de_tres_juntas_se_ejecutan_las_que_entran`, `test_cuentan_las_rechazadas_las_invalidas_y_las_consultas`, `test_corte_por_llamadas_sin_texto_final`, `test_respuesta_cortada_por_tokens` |
| FR-030 Modelo no disponible | PRO `test_ollama_errores`, `test_claude_errores`, `test_claude_se_niega`, `test_compatible_errores`, `test_compatible_falla_persistente`; A2A `test_modelo_no_disponible`, `test_falla_del_modelo` |
| FR-031 Secretos | ENV `test_no_lee_el_entorno_del_sistema`, `test_la_api_key_no_se_muestra`, `test_la_api_key_compatible_no_se_muestra`, `test_env_example_tiene_todas_las_variables_vacias`; REG `test_la_api_key_se_enmascara`; A2A `test_la_api_key_no_aparece_en_ningun_lado` |
| FR-032 Terminal con nombre y color | REG `test_simbolo_de_cada_evento`, `test_nombre_alineado_y_repetido_en_cada_linea`, `test_color_por_rol_en_una_terminal`, `test_ana_y_bruno_se_distinguen_por_el_nombre`; A2A `test_los_logs_permiten_reconstruir_lo_que_paso` |
| FR-033 Log por agente | REG `test_evento_en_el_log`, `test_dos_registros_no_se_mezclan`; A2A `test_los_logs_permiten_reconstruir_lo_que_paso` |
| FR-034 Español y UTF-8 | REG `test_nombre_alineado_y_repetido_en_cada_linea`; A2A `test_mensaje_y_respuesta`, `test_pedido_mal_formado`; EQU `test_levantar_un_subconjunto_y_detener_desde_otra_terminal` (salida real de los procesos) |
| FR-035 Levantar todo o un subconjunto | EQU `test_sin_ids_levanta_el_tablero_y_los_seis`, `test_levantar_un_subconjunto_y_detener_desde_otra_terminal` |
| FR-036 Un componente que no arranca | EQU `test_un_agente_que_no_arranca_detiene_todo`, `test_vence_el_tiempo_de_arranque`, `test_levantar_con_un_puerto_ocupado` |
| FR-037 Detener sin restos ni procesos ajenos | EQU `test_interrumpir_el_lanzador`, `test_interrumpir_durante_el_arranque`, `test_matar_el_lanzador_no_deja_procesos`, `test_detener_con_el_puerto_usado_por_otro_programa`, `test_el_puerto_de_control_ignora_lo_que_no_es_detener` |
| FR-038 Comando `mensaje` | EQU `test_mensaje_*` |

## Criterios de éxito

| SC | Cómo se verifica |
|---|---|
| SC-001 Séptimo agente sin código | CFG `test_septimo_agente_solo_con_configuracion` |
| SC-002 Herramientas exactas | HER `test_se_ofrecen_las_de_agente_yaml_sin_cambios`; A2A `test_el_po_crea_una_story` |
| SC-003 Historial a nombre del agente | HER `test_la_identidad_no_la_elige_el_modelo`; A2A `test_un_mensaje_no_cambia_identidad_ni_herramientas` |
| SC-004 Ceremonia en toda la cadena | A2A `test_la_ceremonia_llega_a_toda_la_cadena` |
| SC-005 Profundidad nunca superada | A2A `test_la_cadena_se_corta_en_la_profundidad_maxima` |
| SC-006 Sigue atendiendo después de cada error | A2A: cada test de error termina con `sigue_atendiendo`; HER `test_tablero_caido_y_de_vuelta` |
| SC-007 Errores de configuración claros | CFG, sección de errores; ENV `test_errores_nombran_la_variable` |
| SC-008 Repetible, sin internet ni costo | 10 corridas seguidas de A2A y EQU (T066) |
| SC-009 Listo en menos de 1 minuto, sin restos | Medido en T067; EQU para los restos |
| SC-010 Reconstruir lo que pasó | A2A `test_los_logs_permiten_reconstruir_lo_que_paso` |
| SC-011 API key nunca visible | A2A `test_la_api_key_no_aparece_en_ningun_lado` |
| SC-012 Spec 001 en verde | Suite completa |

## Edge cases

| Caso | Test |
|---|---|
| Tablero apagado al levantar un agente | CFG `test_arranque_sin_tablero` |
| Puerto ocupado o repetido | CFG `test_arranque_con_puerto_ocupado`, `test_puerto_repetido` |
| Sin carpeta de rol o sin puerto | CFG `test_falta_la_carpeta_del_rol`, `test_puerto_de_agente_invalido` |
| Consultado configurado pero no levantado | A2A `test_consultado_no_levantado` |
| Argumentos inválidos | HER `test_argumentos_invalidos`; BUC `test_argumentos_que_no_son_un_objeto`, `test_cuentan_las_rechazadas_las_invalidas_y_las_consultas` |
| Varias llamadas y solo algunas entran | BUC `test_de_tres_juntas_se_ejecutan_las_que_entran` |
| Respuesta vacía | BUC `test_respuesta_vacia_es_un_error` |
| Dos mensajes casi juntos | BUC `test_una_conversacion_se_procesa_de_a_un_mensaje_y_en_orden` |
| Conversación más larga que el contexto | BUC `test_recorta_los_intercambios_mas_antiguos`, `test_un_mensaje_que_no_entra_no_llega_al_modelo` |
| Resultados que no entran en el contexto | BUC `test_un_resultado_que_no_entra_en_el_contexto`, `test_de_varios_resultados_se_reemplaza_el_que_no_entra`, `test_si_ni_asi_entra_responde_solo_el_aviso` |
| Quien escribe se desconecta | A2A `test_quien_escribe_se_desconecta`, `test_si_quien_escribe_se_desconecta_los_cambios_quedan` |
| Mensaje con instrucciones para cambiar identidad o herramientas | A2A `test_un_mensaje_no_cambia_identidad_ni_herramientas` |

## Lo que no cubren los tests

- Modelos reales: Gemini (proveedor compatible) u Ollama se prueban en T068; Claude no se prueba (tiene
  costo). La calidad de los agentes se valida en la spec 005.
- La revisión previa de `scripts/recorrido_equipo.py`: se probó a mano contra un servidor local (T073).
- Ctrl+C con el teclado: los tests usan la señal equivalente. Se prueba a mano (quickstart, sección 2,
  paso 8).
