# SYSD — Acta operativa de integración real
**Folio:** SOL-INTEGRACION-BUZON-20261209 · **Fecha:** 9 de diciembre de 2026
**Proyecto:** SYSD – Soporte e IA Sol Ligero · **Ubicación:** Puruándiro, Michoacán.
**Política:** presupuesto externo nuevo $0 MXN; sin llamadas de IA de pago, datos personales de clientes, publicidad, impresión ni contacto externo.

## Evidencias primarias obtenidas en GitHub

| Prueba | Evidencia | Resultado |
|---|---|---|
| Caso estable #10, 21 tests | [run 48390060577](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/48390060577) | SUCCESS, 21/21, `SIN_CAMBIOS`; no duplicó el caso |
| Nuevo ingreso general, primer test | [run 48391801790](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/48391801790) | SUCCESS, 8/8; cola vacía sin falsos positivos |
| Ingreso real issue #12 | [run 48391983643](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/48391983643) | SUCCESS, 9/9; 1 encargo ficticio procesado y 10 fichas `DEP-00..09` archivadas, 10/10 SHA-256 verificados |
| Recibo automático del issue #12 | [run 48392226253](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/48392226253) | SUCCESS; 9/9; archivos archivados **antes** de publicar recibo por `github-actions[bot]` |
| Segunda corrida con estado persistente | [run 48392321836](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/48392321836) | SUCCESS; 9/9; `SIN_CAMBIOS`, 0 fichas nuevas, 0 recibos duplicados |

**Origen del caso ficticio:** [issue #12](https://github.com/adolfoabrahamcoria-collab/DYSD/issues/12) · **Recibo del bot:** [comentario 7563975551](https://github.com/adolfoabrahamcoria-collab/DYSD/issues/12#issuecomment-7563975551).

## Componentes introducidos en `sysd-prueba-autonoma`

- `sysd_autonomo/buzon_ficticio.py`: lectura de issues con bloque `SYSD-INTAKE-V1`, esquema exacto, folios `SYSD-SIM-AAAAMMDD-NNN`, propietario verificado, solo casos ficticios aprobados; categorías controladas Android, iPhone y PC; rechazo de datos extra y más de cinco ingresos por ciclo.
- `sysd_autonomo/registrar_recibos.py`: valida hashes de diez fichas en disco tras cargar artefacto y publica únicamente un recibo de GitHub con el token temporal del workflow.
- `sysd_autonomo/test_buzon_ficticio.py`: pruebas sin red de privacidad, rutas, rechazo de casos, idempotencia, integridad y recibos.
- `.github/workflows/sysd-buzon-piloto.yml`: pruebas de GitHub de solo lectura.
- `.github/workflows/sysd-buzon-recibo-ensayo.yml`: prueba de extremo a extremo con `issues:write` en rama de trabajo; producida, verificada y no recurrente por horario.
- `.github/workflows/sysd-buzon-programado.yml`: diseño del cron. **Un archivo que solo existe en rama secundaria no activa GitHub Actions schedule de producción**.

## Estado de producción y límites

1. **IMPLEMENTADO Y PROBADO:** leer entrada ficticia aprobada, validar esquema/autor, crear diez borradores, archivar evidencia, emitir recibo de bot, reconocerlo desde un nuevo runner y evitar duplicados.
2. **NO DESPLEGADO EN MAIN:** [PR #13](https://github.com/adolfoabrahamcoria-collab/DYSD/pull/13) es borrador con el cron `31 */6 * * *`, revisión pendiente. No atribuirle ejecuciones `schedule` mientras no se fusione.
3. **HIGIENE DE SECRETOS SIN FUSIONAR:** [PR #11](https://github.com/adolfoabrahamcoria-collab/DYSD/pull/11) elimina `GEMINI_API_KEY` de los pasos del cron anterior. El código Python del piloto no usa esa clave, pero `main` todavía la inyecta en el YAML actual.
4. **NO ACEPTA CLIENTES REALES:** requiere un proceso separado de recepción privada, autorización, cotización y protección de datos. No trata Google Docs como una cola ejecutable ni habilita publicidad automática.
5. **NO PRUEBA GEMINI MULTIAGENTE:** diez fichas generadas por reglas Python no acreditan once agentes autónomos. Su análisis en Gemini y el dictamen independiente de Claudia se mantienen separados.
6. **RETENCIÓN LIMITADA:** artefactos de prueba expiran según retención configurada (3 días). Si se requiere conservación documental duradera, implementar archivado seguro con controles de presupuesto y privacidad.
7. **SEGURIDAD DE MAIN:** no se fusionó PR ni se modificó main en esta jornada. Cualquier despliegue requiere revisión y aprobación humana de Dirección.

## Transferencia a la mesa

Índice para Gemini/Claudia en Drive: https://docs.google.com/document/d/1tV6EK0RcblybpYwuopuk8UGhjHOEFa1KLA958ri_dXc/edit

- Código buzón y recibos (D1): https://docs.google.com/document/d/1xXZT-iRyKbq8jidNB12UBfMKQm9RV6CNLmi9i-vir_k/edit
- Tests/workflows (D2): https://docs.google.com/document/d/1l5E5Cy9rPqH1rxwaIS5MxNIZ3L9AOe98H8CIKC2EOS4/edit

**Próximos hitos verificables:** revisión técnica y de seguridad PR #11/#13; activación programada en main solo con aprobación; verificación de la primera corrida schedule y de un segundo schedule SIN_CAMBIOS; diseño separado de entrada de clientes reales si Dirección lo solicita. No afirmar «90 % SYSD» sin acordar indicadores de todo el negocio.
