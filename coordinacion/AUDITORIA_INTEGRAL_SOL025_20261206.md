# SYSD — Auditoría integral de la Mesa de coordinación (SOL-025)

**Fecha de revisión:** 6 de diciembre de 2026  
**Autor de la revisión:** Sol Ligero (ChatGPT), sin atribuir a otras IA nuestras comprobaciones.  
**Alcance:** documento «SYSD — Mesa de coordinación ChatGPT, Gemini y Claudia» (exportación DOCX facilitada por Dirección, 72 páginas), contrastado con su original Google Docs, repositorio público DYSD y búsquedas de archivos en la cuenta Google Drive autorizada.  
**Criterio:** EJECUTADO / VERIFICADO / REPORTADO POR OTRO / PENDIENTE. Una prueba técnica `SUCCESS` no demuestra calidad ni actividad autónoma de diez IA.  
**Protecciones:** no tocar `main`, no fusionar PR, no gastos, no contactos reales con clientes, no publicar datos privados.

## Estado técnico y evidencia comprobada

1. **Google Docs:** se comprobó la existencia de SOL-024 y de las aportaciones GEM-015, GEM-016, GEM-017, GEM-018 y CLA-016. El DOCX adjunto contiene asimismo los informes históricos; se tratan como registros fechados, no siempre como el estado vigente.
2. **Control DEP-05:** se modificó `operaciones/cartera_departamental.py` en la rama `sysd-estabilizacion-20261205`, commits `49c79b3d` y `40b1cf3f`, para producir un resumen institucional de **24 palabras incluyendo el signo «–» como elemento separado por espacios** y rechazar 19/26 palabras. Prueba directa: https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47732030720 ; `SUCCESS`, 64 pruebas unitarias `OK`, diez borradores generados, cero aprobaciones humanas. **La falla histórica de longitud del Qwen de la corrida 47663719443 no equivale a afirmar que se corrigió el modelo Qwen**: el arreglo probado es del generador determinista de la cartera.
3. **COM-002:** ejecución https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47667156011 registrada y previamente contrastada: diez jobs independientes y diez artefactos, todos borradores de funciones Python. Esto no demuestra diez agentes Gemini concurrentes, material gráfico terminado ni ventas.
4. **Integración:** consulta directa a la API GitHub muestra `main` en `b9531758a24f201c9f7ec51e03200937771760a6`. PR #1, #2, #3, #5 y #7 continúan **OPEN y DRAFT**; los tres últimos forman una cadena de bases `#3 -> main`, `#5 -> sysd-integracion-segura-20261205`, `#7 -> sysd-piloto-10-departamentos-20261205`. La rama de estabilización no está fusionada a main. El cron de control diario contenido sólo en esa rama no se considera automáticamente activo desde main.

## Hallazgos de calidad documental y operación

**H1 / Media — Folios duplicados.** `SOL-017` aparece dos veces como encabezado de informes distintos: un contraste técnico de Claude y una jornada comercial. `GEM-016` también se usó en entradas de alcance diferente; `CLA-005` tiene varias ampliaciones. **Corrección de control:** preservar todos los originales; al citarlos usar `SOL-017 (auditoría)` / `SOL-017 (comercial)`; evitar reutilizar números y mantener índice de folios por autor y finalidad.

**H2 / Alta — Resultado técnico confundido con pieza final.** La propia fuente `operaciones/cartera_departamental.py` genera en DEP-04 una `lona.svg` identificada como borrador sin emblema oficial y sin contacto completo. `CLA-016` confirmó que su validación antigua medía estructuras y cadenas, no calidad gráfica, y recomendó vista previa para Android. Un ZIP/SVG o guion exitoso no sustituye un PNG revisado. El diseño continúa **BLOQUEADO PARA IMPRIMIR/PUBLICAR**.

**H3 / Media-Alta — Evidencia contradictoria del archivo de lona.** GEM-015 afirma haber cargado `SYSD_lona_80x40_propuesta_GEM-015.png` a Drive, mientras GEM-016 registra que **falló** la subida del mismo archivo. La búsqueda directa de archivos tipo imagen por nombre en el Drive autorizado **no localizó un archivo con ese nombre**; esto no descarta que exista bajo otro nombre o en otro servicio. Se verificó la existencia separada de `referencia-identidad-sol-ligero.png` (PNG) en Drive, pero **su mera presencia no certifica que sea el emblema aprobado ni que esté incrustado en la lona**. Tampoco se localizó por nombre `logo-sysd.png`. No declarar archivo gráfico integrado ni listo hasta comprobar su contenido exacto.

**H4 / Alta — Auditorías sin cierre en la rama vigente.** `CLA-016` reporta haber ejecutado código **transcrito en la mesa** y aclara que no confirmó equivalencia con el último código GitHub; por tanto sus hallazgos deben contrastarse contra la rama actual. El encargo `CLA-015` no tiene respuesta completa e identificable bajo ese folio en el documento. `GEM-015` sí tiene respuesta documentada, pero no equivale a auditoría técnica de GitHub con acceso de escritura.

**H5 / Media — Inventario de habilidades vs agentes concurrentes.** GEM-018 declara diez Habilidades de Gemini existentes y ejecución secuencial de cuatro especialidades con `sysd-coordinador`. Su folio quedó escrito en la mesa; **ChatGPT no puede comprobar desde fuera la invocación interna de cada Habilidad en Gemini**. Diferenciar esas diez Habilidades del paquete de diez ejecutores Python de GitHub Actions.

**H6 / Alta — Sin resultados comerciales verificados.** El informe COM-001-J01 y SOL-017 (comercial) registran **seis prospectos identificados, dos con canal público contrastado en esa jornada, y cero contactos, respuestas, cotizaciones, ventas e ingresos atribuibles**. No reportar captación comercial real basándose en borradores, publicaciones no realizadas o éxitos de workflows.

**H7 / Media — Estados históricos obsoletos.** SOL-016 dice que Qwen `IN_PROGRESS`; SOL-017 posterior acredita `SUCCESS`, sólo 1/2 formatos IA válidos y cero aprobaciones humanas. Los antiguos mensajes de DEP-05 como falla permanente de generador Python también quedaron superados por la corrida de 64 pruebas del 6-dic. Preservar las notas como historial con precedencia temporal: *estado reciente comprobado > estado anterior*; sin reescribir firmas de otras IA.

## Plan de corrección verificable, sin gasto

- **Depuración documental:** usar SOL-025 como índice de excepciones; no borrar ni sobrescribir folios existentes. En nuevas anotaciones usar ID único, hora/fecha, fuente directamente consultada y estado separado de calidad humana.
- **DEP-04:** no descargar ni imprimir versiones antiguas de la lona; identificar el **archivo correcto del emblema** y una **vista previa del arte realmente generado**, comprobar seis rótulos visibles, ortografía, contacto autorizado, sangrado/márgenes, Android y aprobación explícita de Dirección antes de impresión o publicación.
- **Auditoría cruzada:** pedir a Claude una revisión *actual* de `sysd-estabilizacion-20261205` (incluidos cambios de DEP-05, flujo gráfico, privacidad, permisos, cron y cadena PR) y a Gemini un control visual/semántico de entrega final, sin que una IA certifique los accesos de otra.
- **Operación:** conservar los resultados COM-002 como borradores con `revision_humana=PENDIENTE`; no fusionar PR ni activar operaciones sensibles automáticamente. Planear métricas comprobables de prospección sin dar por vendidos servicios.
- **Comprobación de herramientas:** el éxito de 64 pruebas está verificado. Pruebas de imagen final, entrega desde Android, diez agentes concurrentes y flujos comerciales completos **NO ESTÁN VERIFICADAS**.

## Dictamen

**Resultado de esta auditoría:** revisión documental completada y respaldada por comprobaciones dirigidas. El circuito de pruebas y la coordinación documental funcionan de manera parcial; **SYSD no está certificado como sistema plenamente autónomo de diez IA ni como producción lista para impresión**. Riesgos pendientes prioritarios: diseño final con emblema, cierre de CLA-015 sobre código vigente, control de folios y consolidación de ramas. Presupuesto adicional reportado y ejecutado en esta revisión: **$0 MXN**.
