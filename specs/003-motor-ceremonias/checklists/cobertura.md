# Cobertura de tests: spec 003 (motor de ceremonias)

Qué test cubre cada requisito, criterio de éxito y edge case. Archivos en `tests/`. Todos usan el
modelo falso o participantes simulados (principio VI, nivel a).

Abreviaturas: **AG** `test_agenda.py`, **MO** `test_motor.py`, **AC** `test_acta.py`,
**CC** `test_ceremonia_comando.py`, **PP** `test_ceremonia_punta_a_punta.py`,
**CO** `test_conocimiento.py`, **CF** `test_agente_configuracion.py`, **A2** `test_agente_a2a.py`,
**EN** `test_agente_entorno.py`.

## Requisitos funcionales

| FR | Tests |
|---|---|
| FR-001 avance y carpeta del acta | CC `test_comando_de_punta_a_punta`; PP `test_refinement_de_una_story` |
| FR-002 id de la corrida en todos los pedidos | CC `test_ceremonia_completa` (id válido, `contextId` y ceremonia en los logs, historial filtrado) |
| FR-003 ceremonia inexistente o equipo caído | CC `test_ceremonia_inexistente`, `test_agenda_invalida`, `test_sm_no_levantado`, `test_un_participante_caido` |
| FR-004 solo el SM facilita | A2 `test_solo_el_sm_facilita`; CF `test_solo_el_sm_facilita_en_el_repo_real`; AG `test_el_facilitador_tiene_que_facilitar_la_ceremonia`; CC `test_no_facilita_esa_ceremonia` |
| FR-005 una ceremonia a la vez | CC `test_en_curso_y_detener` |
| FR-006 agenda en `ceremonias/<nombre>.yaml` | AG `test_agenda_valida_con_los_cinco_tipos`, `test_agenda_real_del_refinement` |
| FR-007 campos de cada paso | AG `test_agenda_valida_con_los_cinco_tipos`, `test_errores_de_la_agenda` |
| FR-008 cinco tipos, motor genérico | AG `test_agenda_valida_con_los_cinco_tipos`; MO tests de tipos de paso; CC `test_en_la_ronda_independiente_no_se_puede_consultar` (agenda nueva sin código) |
| FR-009 validación antes de arrancar | AG `test_errores_de_la_agenda`, `test_varios_problemas_juntos`; CF `test_agenda_invalida_impide_arrancar`, `test_agenda_invalida_se_informa_junto_con_lo_demas` |
| FR-010 contenido del turno | MO `test_texto_del_turno`; CC `test_ceremonia_completa` |
| FR-011 responder, herramientas, consultas o pasar | MO `test_discusion_en_orden_fijo_termina_cuando_todos_pasan`; PP (herramientas del tablero en los turnos) |
| FR-012 orden fijo de pasos y turnos | MO `test_discusion_en_orden_fijo_termina_cuando_todos_pasan`, `test_misma_agenda_y_mismo_guion_dan_la_misma_secuencia` |
| FR-013 fin de la discusión | MO `test_discusion_en_orden_fijo_termina_cuando_todos_pasan`, `test_discusion_termina_en_su_limite_de_vueltas` |
| FR-014 ronda independiente | MO `test_ronda_independiente_pide_a_todos_a_la_vez`, `test_la_ronda_va_sin_consultas`; A2 `test_sin_consultas_no_ofrece_consultar`, `test_sin_consultas_vale_solo_para_ese_mensaje`; CC `test_en_la_ronda_independiente_no_se_puede_consultar` |
| FR-015 sin respuesta o falla | MO `test_vacio_sin_respuesta_y_falla_se_registran_y_sigue`; CC `test_un_turno_que_no_llega_a_tiempo`; EN `TIEMPO_MAXIMO_TURNO` |
| FR-016 rechazos del tablero en el acta | MO `test_los_cambios_son_el_historial_tal_cual`; AC `test_contenido_del_markdown`; PP (rechazo de Dev Bruno) |
| FR-017 límites configurables | MO `test_stories_del_comando_solo_achican`; CC `test_stories_viaja_al_facilitador` |
| FR-018 cierre por límite, cierre siempre | MO `test_limite_de_la_ceremonia_reserva_el_cierre`, `test_limite_de_la_ceremonia_dentro_de_una_story`, `test_limite_de_la_story_pasa_a_la_siguiente`, `test_una_ronda_que_no_entra_no_se_pide`, `test_una_ronda_que_no_entra_en_la_ceremonia_no_se_pide` |
| FR-019 criterio de entrada | MO `test_sin_candidatas_no_hay_turnos`; AC `test_acta_sin_candidatas` |
| FR-020 resultado desde el tablero | MO `test_el_resultado_sale_del_tablero`, `test_el_estado_final_es_el_del_tablero_al_terminar`; PP |
| FR-021 contenido del acta | AC `test_escribe_json_y_markdown`, `test_contenido_del_markdown`; PP |
| FR-022 Markdown y JSON en UTF-8 | AC `test_escribe_json_y_markdown`, `test_pasos_y_resultados_se_serializan_como_en_el_contrato` |
| FR-023 sin secretos | AC `test_sin_secretos`; PP (API key en el texto del cierre) |
| FR-024 acta interrumpida | MO `test_cancelada_a_mitad_queda_interrumpida`, `test_un_error_inesperado_queda_interrumpida`; CC `test_en_curso_y_detener`, `test_apagar_el_sm_completa_el_acta`, `test_al_arrancar_cierra_las_actas_en_curso` |
| FR-025 resumen del cierre | MO `test_cierre_le_habla_al_facilitador`, `test_si_el_cierre_no_responde_el_acta_se_completa_igual`; AC `test_resumen_no_disponible` |
| FR-026 agenda del Refinement | AG `test_agenda_real_del_refinement`; PP |
| FR-027 regla de estimación | MO `test_leer_estimacion`, `test_diverge`, `test_valor_final`, `test_sin_divergencia_gana_la_mas_votada`, `test_divergencia_discusion_y_reestimacion`, `test_si_sigue_divergente_queda_la_mayor`, `test_si_no_entra_la_reestimacion_queda_la_mayor`, `test_registra_el_primero_que_puede_estimar`; PP |
| FR-028 agendas sin dominio | AG `test_la_agenda_real_no_menciona_el_producto` |
| FR-029 conocimiento de proceso | CO `test_cada_rol_tiene_sus_documentos`, `test_el_dor_nombra_los_criterios_y_los_duenos_exclusivos`, `test_los_documentos_comunes_son_iguales_en_todos_los_roles`, `test_sala_limpia` |
| FR-030 límite de tamaño | CO `test_el_conocimiento_entra_en_el_limite`; CF `test_el_conocimiento_no_puede_superar_el_limite`, `test_el_conocimiento_en_el_limite_arranca`; EN |

## Criterios de éxito

| SC | Cómo se verifica |
|---|---|
| SC-001 siempre queda acta | CC `test_ceremonia_completa`, `test_en_curso_y_detener`, `test_apagar_el_sm_completa_el_acta`, `test_al_arrancar_cierra_las_actas_en_curso` |
| SC-002 misma secuencia | MO `test_misma_agenda_y_mismo_guion_dan_la_misma_secuencia` |
| SC-003 nunca supera el límite de turnos | MO `test_limite_de_la_ceremonia_reserva_el_cierre`, `test_una_ronda_que_no_entra_en_la_ceremonia_no_se_pide`; PP |
| SC-004 cambios del tablero = historial de la corrida | MO `test_los_cambios_son_el_historial_tal_cual`; CC `test_ceremonia_completa`; PP |
| SC-005 estado y DoR iguales al tablero | PP |
| SC-006 el acta se entiende en menos de 5 minutos | Prueba del usuario (T044) |
| SC-007 agenda nueva sin código | AG `test_cambiar_el_texto_no_requiere_codigo`; CC `test_en_la_ronda_independiente_no_se_puede_consultar` |
| SC-008 1 story entra en la cuota gratuita | Prueba del usuario (T044) |

## Edge cases

| Caso | Tests |
|---|---|
| Respuesta vacía = pasó | MO `test_vacio_sin_respuesta_y_falla_se_registran_y_sigue` |
| Un agente cae a mitad | MO `test_vacio_sin_respuesta_y_falla_se_registran_y_sigue`; CC `test_un_turno_que_no_llega_a_tiempo` |
| Cae el SM | CC `test_apagar_el_sm_completa_el_acta`, `test_al_arrancar_cierra_las_actas_en_curso`, `test_el_sm_deja_de_responder` |
| Límite de uso del proveedor | Spec 002 (reintentos); acá termina en `sin_respuesta`: CC `test_un_turno_que_no_llega_a_tiempo` |
| Uno solo o nadie estima | MO `test_una_sola_estimacion_valida_no_diverge`, `test_sin_estimaciones_no_hay_registro` |
| Estimación fuera de la escala | MO `test_leer_estimacion`, `test_una_sola_estimacion_valida_no_diverge` |
| La story cambia de estado por fuera | MO `test_el_estado_final_es_el_del_tablero_al_terminar` |
| El ajuste deja sin candidatas | MO `test_si_el_ajuste_deja_sin_candidatas_va_al_cierre` |
| Dos disparos en el mismo segundo | CC `test_en_curso_y_detener` (el segundo se rechaza). Si la primera ya terminó en ese segundo, el facilitador espera al segundo siguiente para no repetir la carpeta: no tiene test propio (dependería del reloj) |
| El cierre falla | MO `test_si_el_cierre_no_responde_el_acta_se_completa_igual`; AC `test_resumen_no_disponible` |
| Ctrl+C en la terminal del comando | CC `test_ctrl_c_no_detiene_la_ceremonia` |
| Acta bloqueada al escribir (Windows) | AC `test_reintenta_si_el_archivo_esta_bloqueado`, `test_falla_si_sigue_bloqueado` |
