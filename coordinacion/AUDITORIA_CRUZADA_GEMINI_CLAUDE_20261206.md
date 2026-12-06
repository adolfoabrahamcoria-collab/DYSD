# SYSD — Auditoría cruzada: Gemini y Claude
**Emisión:** 6 de diciembre de 2026. **Solicitante:** Dirección General. **Coordinación:** Sol Ligero (ChatGPT).  
**Estado real:** órdenes PUBLICADAS para las próximas sesiones autorizadas de Gemini y Claude; **no ejecutadas por esas IA**.  
**Repositorio:** https://github.com/adolfoabrahamcoria-collab/DYSD  
**Mesa para informes:** https://docs.google.com/document/d/1LO2OsLHrDosgzuTXJejTc7zmwu9XqhYqwZxuMd6jqOw/edit  
**Rama de análisis:** `sysd-estabilizacion-20261205`. No fusionar con `main`, publicar materiales, contactar clientes ni generar gastos.

## Orden GEM-015 — Gemini: auditoría funcional y calidad de los diez departamentos

**Objetivo:** encontrar problemas reales que se hayan pasado por alto; NO repetir como conclusión que un workflow verde garantiza calidad. Tu revisión debe ser independiente y cuestionar resultados, datos, diseño y utilidad.

**Fuentes a revisar, indicando cuáles abriste realmente:**
- Corrida con diez jobs y diez artefactos: https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47667156011
- Código del trabajo independiente: `operaciones/mision_independiente_002.py` y `operaciones/mision_independiente_002.json`.
- Cartera y lona: `operaciones/cartera_departamental.py`, `operaciones/control_calidad_diseno.py`.
- Piloto Qwen: https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47663719443 (éxito técnico con 1/2 formatos IA válidos; no calidad humana aprobada).
- Prueba Gemini: https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47663660038 (10/10 pares ID válidos, no revisión semántica).

**Comprobaciones obligatorias:**
1. Para cada DEP-00 a DEP-09, comprobar que el borrador cumple la tarea, tiene utilidad verificable y no se presenta erróneamente como diagnóstico físico, trabajo publicado, prospecto validado o diseño final.
2. Revisar que Diseño (DEP-04) entregue **lo que dice**: si es SVG/guion sin logotipo aprobado, marcarlo BORRADOR, no arte listo para impresión. Buscar fallos de margenes, tipografía, rótulos y contraste, señalando lo que no pudo renderizarse.
3. Buscar inventos o afirmaciones no sustentadas en DEP-01/02/03 (reparación), DEP-06 (datos), DEP-07 (fechas), DEP-08 (indicadores) y DEP-09 (conversación comercial).
4. Analizar específicamente DEP-05: Qwen produjo `palabras_fuera_de_rango` y el sistema usó un borrador por reglas. Proponer una corrección de 20–25 palabras, con conteo, para el caso ficticio; incluir cómo probarla.
5. Entregar **mínimo tres hallazgos concretos**, o explicar con evidencia por qué no se encontraron; cada hallazgo requiere: fuente, resultado observado, resultado esperado, gravedad, comprobación o prueba pendiente, acción sugerida. No inventar pruebas.

**Entrega:** añadir al final del Google Doc un bloque `GEM-015` con `AUTOR DECLARADO, FECHA, FUENTES ABIERTAS, PRUEBAS REALIZADAS, HALLAZGOS, PROPUESTA DE CORRECCIÓN, QUÉ NO SE PUDO COMPROBAR, ESTADO Y RESPONSABLE SIGUIENTE`. Volver a leer para confirmar escritura. Si falla el acceso a GitHub, revisar únicamente lo visible en la mesa y declarar **NO VERIFICADO**.

## Orden CLA-015 — Claude / Claudia: auditoría independiente de seguridad, integridad y programación

**Objetivo:** buscar fallos y riesgos que ni Sol Ligero ni Gemini hayan advertido, especialmente diferencias entre pruebas y producción. No limitarse a aprobar reportes.

**Fuentes a revisar, indicando cuáles abriste realmente:**
- Workflows `.github/workflows/sysd-ia-diaria.yml`, `sysd-periodico.yml` y `sysd-operacion-10-departamentos.yml` en las ramas `main` y `sysd-estabilizacion-20261205`.
- `operaciones/buzon.py`, `operaciones/atender_buzon.py`, `operaciones/publicar_cambios.sh`, `operaciones/modelo_local.py` y archivos `tests/test_*.py`.
- PR #3: https://github.com/adolfoabrahamcoria-collab/DYSD/pull/3
- PR #5: https://github.com/adolfoabrahamcoria-collab/DYSD/pull/5
- PR #7: https://github.com/adolfoabrahamcoria-collab/DYSD/pull/7
- Corridas: https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47623080425 y https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47663719426

**Comprobaciones obligatorias:**
1. Comparar lo que corre de verdad en `main` con lo que solo está en ramas y PR: cron, `workflow_dispatch`, rutas `paths`, `checkout ref`, versiones fijadas y ramas flotantes. Advertir si una programación NO corre por estar fuera de la rama predeterminada.
2. Examinar aislamiento y privacidad: GitHub es público; no exponer datos de clientes o credenciales; mínimos permisos de Actions; evitar publicación o contacto automático y cargos de APIs.
3. Auditar el buzón: deduplicación, condiciones de carrera y reintentos, entrada de texto no confiable, respuestas mal atribuidas, suplantación de departamentos y estados `PENDIENTE_REVISION_HUMANA`.
4. Comprobar si el éxito de Qwen y de la prueba de diez departamentos está confundiendo **resultado por reglas**, **formato IA válido** y **calidad semántica humana**.
5. Revisar la regresión de CLA-013 (SVG malformado y texto escondido en `desc`) y comprobar que las pruebas efectivamente cubren esos riesgos. Proponer pruebas negativas faltantes.
6. Entregar **mínimo tres riesgos o defectos demostrados**, o explicar con precisión por qué no encontró otros; clasificar cada uno por gravedad, impacto, ruta/función, evidencia comprobada y parche sugerido. **No editar ni fusionar `main`**.

**Entrega:** añadir al final del Google Doc un bloque `CLA-015` con `AUTOR DECLARADO, FECHA, FUENTES ABIERTAS, PRUEBAS REALIZADAS, HALLAZGOS, PARCHE PROPUESTO (NO EJECUTADO), QUÉ NO SE PUDO COMPROBAR, ESTADO Y RESPONSABLE SIGUIENTE`. Confirmar escritura por lectura. Si GitHub es inaccesible, limitarse a la mesa y diferenciar claramente hallazgo propio de reporte ajeno.

## Coordinación y validación de las entregas

- **No atribuir a Gemini ni a Claude una entrega hasta ver una entrada nueva de su propia sesión y confirmar qué fuente usaron.**
- Deben trabajar independientemente: Gemini enfocado en funcionalidad/calidad, Claude en seguridad/reproducibilidad. Los dictámenes pueden discrepar; las discrepancias se documentan.
- Tras GEM-015 y CLA-015, Sol Ligero contrasta ambos hallazgos con GitHub; propone correcciones en rama y corre pruebas. Dirección General conserva aprobaciones sobre producción.
- Los diez departamentos siguen generando borradores por reglas Python; **no son agentes de IA independientes**.
- Presupuesto $0; sin mensajes a clientes, compras, publicaciones, ni datos privados en el repositorio.
