# SYSD — Estado operativo verificado · 9 de diciembre de 2026

Folio: SOL-OPS-90-20261209. Responsable de ejecución técnica: Sol Ligero.
Alcance: **rama de prueba utilizada por la programación de GitHub**, no la rama principal.
Revisión documental: interna. No publica ni autoriza publicidad, reparación ni impresión.

## Ejecutado y comprobado

- Se actualizó `sysd-prueba-autonoma` mediante avance rápido (sin fusionar PR ni modificar `main`).
- Se eliminó la dependencia de claves de IA en `departamentos_ia.py`: aunque el runner reciba `GEMINI_API_KEY`, el programa la ignora y produce borradores de respaldo por reglas, **sin llamada a IA de pago**.
- Se reemplazó el caso fijo de `caso_coordinado.py` por lectura directa de la API pública de GitHub para el **issue #10**, validando número, URL, propietario, estado, título y palabras básicas del caso autorizado. No se interpretan instrucciones del cuerpo.
- Solo se acepta el caso ficticio Samsung sin carga, modelo desconocido. No se admiten campos de clientes ni mediciones inventadas.
- Se producen diez fichas `DEP-00..09` con folio, fuente, estado, evidencia y controles de calidad. DEP-03 (iPhone) es **NO APLICA**; DEP-04 es un brief gráfico, NO arte final.
- Se registran SHA-256, commit, rama y run_id en el manifiesto. La repetición en una **misma carpeta** sin cambios no duplica fichas; la alteración deliberada genera error.
- Se verificó la cadena idéntica a la secuencia de comandos del workflow periódico de `main` en [GitHub Actions run 48383846907](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/48383846907): **14/14 pruebas**, lectura del issue, cuatro informes originales, diez fichas nuevas y artefacto.
- Además, otras tres corridas del mismo cambio concluyeron correctamente: [48383846903](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/48383846903), [48383846774](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/48383846774), [48383846847](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/48383846847).
- El artefacto `sysd-cadena-verificada` contiene 15 archivos; 10/10 hashes de fichas coinciden con el manifiesto al descargarse. Conservación en Actions: tres días.

## Límites todavía reales

1. **Horario:** el YAML de `main` programa `17 */6 * * *` y toma el código de `sysd-prueba-autonoma`. Aún no se comprobó una **nueva corrida schedule posterior a esta actualización**. La prueba comprobada fue disparada por `push`.
2. **Enrutamiento general:** la lectura de issues no es una bandeja universal de clientes. Solo acepta el issue ficticio #10, que está explícitamente autorizado. No convertir un documento compartido de Google Docs en cola ejecutable.
3. **Deduplicación persistente:** no hay todavía almacenamiento entre runners efímeros para impedir repetir el mismo folio en la próxima programación; cada corrida archiva una evidencia nueva.
4. **Calidad:** todos los entregables permanecen en `BORRADOR_PENDIENTE_REVISION`, sin reparaciones, diagnósticos físicos ni cotizaciones reales acreditadas.
5. **Gráficos:** lona y materiales comerciales bloqueados para impresión/difusión hasta integrar archivo oficial de emblema, contacto, revisión visual y aprobación humana.
6. **Otras inteligencias:** ninguna corrida Python demuestra que las once habilidades interactivas de Gemini ni Claudia ejecutaron tareas desde este runner. Claudia conserva auditoría independiente.
7. **Ramas/PR:** los PR abiertos y conflictos antiguos se mantienen para revisión separada; no hubo fusiones a `main`.

## Próxima comprobación sin perder el avance

Supervisar la siguiente ejecución `schedule` del [workflow periódico](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/workflows/sysd-periodico.yml): exigir resultado exitoso posterior al commit, `caso_coordinado.json` con issue #10 y `fuente=reglas_python_respaldo` en `resultados_ia.json`. Si falla, registrar log del paso y corregir en rama aislada.

**Criterio de reporte:** funcionamiento técnico comprobado de la cadena de prueba; aún no se puede afirmar «90 % del sistema comercial integral». Presupuesto de API externa consumido por este motor: $0 MXN. No se tocaron `main`, credenciales, clientes ni publicaciones.
