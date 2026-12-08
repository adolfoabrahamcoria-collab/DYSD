# SYSD — Segunda capa de refuerzo H1–H10
**Registro de referencia técnica · 2026-12-07 · Estado: DOCUMENTAL, NO DESPLEGADO**

## Identidad institucional que debe preservarse
- **SYSD — Soporte e IA Sol Ligero.** Responsable: Abraham Coria Ortiz; Puruándiro, Michoacán. Fundación: 2026-09-01. Contacto institucional: WhatsApp 443 383 6347.
- Paleta crema, café y dorado. Logotipo: manos doradas sosteniendo un sol con elementos tecnológicos. Lema: «Tu equipo en buenas manos».
- Servicios: soporte técnico, reparación de computadoras, informática, telefonía móvil, inteligencia artificial y diseño gráfico.
- SYSD **no presta servicios de energía solar ni vende paneles solares**. Los ejemplos ficticios de **diseño gráfico para clientes** que sí vendan paneles solares no cambian el giro ni la marca de SYSD.

## Alcance de la arquitectura
**Capa 1:** diez habilidades existentes DEP-00…DEP-09. Conservan nombres, identidad y competencias; no se crean sustitutos.

**Capa 2:** H1–H10 son **dominios de control operativo de referencia**, no diez habilidades nuevas activas ni nuevas credenciales. Se aplican transversalmente donde corresponda, con adaptaciones a la operación real de SYSD; no se presupone infraestructura empresarial, ITSM, SRE, Vault, servidores, contratos SLA o datos reales todavía no acreditados.

**Base del documento:** especificación proporcionada por Dirección General en el chat del 7-dic-2026. **Completitud visible:** H1–H5 recibidas con sus fichas; H6 recibida parcialmente (cortada durante «Pruebas y aceptación»); H7–H10 solo constan por nombre y orden de prioridad en el texto recibido. No se inventan sus campos faltantes.

## Orden de implantación de referencia
1. **H6 — Gestión de tickets y SLA:** matriz de prioridad, enrutamiento, umbrales y escalado.
2. **H5 — Mesa de ayuda automatizada N1–N2:** triaje, diagnóstico y confianza; derivación.
3. **H3 — Observabilidad y alertas SRE:** fuentes, métricas, alertas declarativas y reversión.
4. **H8 — Respaldos y recuperación:** integridad, restauración probada y continuidad.
5. **H10 — Analítica operativa y reportería:** medición con fuentes demostrables.
6. **H7 — Documentación técnica y KB:** runbooks versionados y control de obsolescencia.
7. **H9 — RPA administrativa:** altas/bajas sujetas a autorización y auditoría.
8. **H4 — Seguridad y vulnerabilidades:** evaluación y parcheo controlado.
9. **H1 — Auditoría y hardening:** baseline CIS/empresa, diff y reversión.
10. **H2 — CI/CD:** artefactos firmados, aprobación de producción y rollback.

## Campos comprobados en el texto recibido
### H1 — Auditoría y hardening de infraestructura
Disparador propuesto: diariamente 02:00 CST, auditoría/dry-run, o ticket manual. Entradas: hosts, SO, baseline con SHA-256, modo, change_ticket_id y approval_token según riesgo. Inventario, acceso y ventana de mantenimiento obligatorios. Diff por severidad y snapshot íntegro previos a apply. Post-check de servicios y conectividad; rollback desde backup con checksum y consola out-of-band solo si está disponible/aprobada. Reintentos transitorios hasta tres con 10/30/90 s; no reintentar permisos denegados. Objetivos propuestos: éxito ≥98 %, fallos <2 %, dry-run <8 min/20 hosts; atención crítica 30 min. Dueño propuesto: líder Infraestructura. Aplicación productiva: N1.

### H2 — CI/CD y despliegue
Entradas: repo_url, commit_sha de 40 hex, release_version SemVer, target_env, artifact_digest, autorización de producción. No-op si el digest ya está sano; dry-run, versión anterior registrada, despliegue progresivo, smoke tests y rollback con post-check. Reintentos transitorios 15/45/135 s. No automatizar reversión destructiva de migraciones irreversibles. Objetivos propuestos: éxito ≥97 %, error <3 %, pipeline <12 min; escalado producción 15 min. Dueño propuesto: Desarrollo/Plataforma. Producción: N1.

### H3 — Observabilidad y alertas
Frecuencia propuesta cada 6 h o ante releases. Entradas service_name, environment, slo_target 90.0…99.999, mode y aprobación para cambios de alertas críticas. Validación de fuentes, reglas y catálogos; simular contra datos históricos, guardar reglas/tableros anteriores, aplicar declarativamente y revertir si fallan. Reintentos 5/15/45 s. Metas propuestas: éxito ≥98 %, ruido <5 %, sincronización <4 min; escalado crítico 20 min. Dueño: SRE. Sin fuentes de telemetría reales, **NO SE DECLARA OPERATIVO**.

### H4 — Seguridad y vulnerabilidades
Frecuencia propuesta semanal, CVE crítica o manual. Escaneo/priorización mediante riesgo CVSS/EPSS/exposición y excepciones; parches únicamente con ventana, baseline, snapshot, aprobación y post-check. Reintentos transitorios 20/60/180 s. Objetivos propuestos: atención de riesgos críticos/altos ≥95 % conforme SLA; rollback/error <3 %; priorización <30 min. Dueño: Seguridad. No utilizar hallazgos inventados.

### H5 — Mesa de ayuda automatizada N1–N2
Disparador: ticket o mensaje autorizado. Validar ticket, solicitante, canal, categoría, payload, confianza y permisos. Si confianza <0.75, hay ambigüedad o privilegios sensibles: preguntar/bloquear. Resolver únicamente acciones N1 limitadas con before/after y verificación; derivar a N2/N3. Reintentos API 5/15/45 s. Metas propuestas: FCR ≥70 %; precisión triaje ≥95 %; FRT <2 min. Dueño: Mesa de Ayuda. Ningún cambio de cuentas privilegiadas.

### H6 — Gestión de tickets y SLA (ficha recibida parcialmente)
Disparador: evento ITSM o temporizador cada 5 min. Entradas: ticket_id, client_tier, impact, urgency, queue_id, elapsed_sla_pct. Calcular prioridad/cola; control de idempotencia; escalar en umbrales 75 %, 90 % y ≥100 %; verificar ITSM y guardar estado previo para compensar. Reintentos de API 5/15/45 s. Metas propuestas: primer enrutamiento ≥96 %, cumplimiento SLA ≥98 %, triaje <30 s. Dueño: Coordinación de Operaciones/SLA. La sección final de pruebas fue cortada y **requiere fuente completa**.

### H7 — Documentación y base de conocimiento
**Pendiente:** el texto recibido incluye el nombre y la prioridad, no una ficha completa verificable.

### H8 — Respaldos y recuperación ante desastres
**Pendiente:** nombre y prioridad recibidos; ficha completa no visible. Cualquier prueba de restauración deberá usar un entorno aislado y evidencia de integridad.

### H9 — RPA administrativa
**Pendiente:** nombre y prioridad recibidos; ficha completa no visible. Altas, bajas y privilegios requieren aprobación efectiva.

### H10 — Analítica operativa y reportería
**Pendiente:** nombre y prioridad recibidos; ficha completa no visible. Las métricas solo pueden declararse reales con fuentes de medición verificables.

## Reglas transversales obligatorias
1. Priorizar **audit_only** o **dry_run**. **apply** exige permiso real, ventana y evaluación de riesgo.
2. Idempotency key persistente y bloqueo de duplicados por operación.
3. Autorización de Dirección General para gasto, impresión, publicación, contratos, cambios productivos, cuentas privilegiadas, datos de clientes o rama `main`.
4. Respaldar antes de mutar, verificar checksum y post-check; si no hay reversión confiable, detener/derivar. Un «rollback simulado» nunca certifica recuperación productiva.
5. Telemetría, folio, ejecución UTC, input validado, modo, diff, decisiones, intentos, resultado, evidencias, hash, rollback y siguiente responsable.
6. Ningún rol o token se concede porque una ficha lo declare. Sin herramientas habilitadas o confirmación persistente: **BLOQUEADO**.
7. Solo reintentar errores transitorios en los límites documentados. En redacción de ejemplos, retardos pueden estar **simulados**, nunca contarse como tiempos efectivos sin medición.
8. Aceptación exige pruebas representativas por dominio y revisión humana. No equiparar 60/60 checks del **simulador Python** con implementación de H1–H10 o skills Gemini.

## Indicadores y restricciones de evidencia
Las cifras de «horas/mes perdidas», «incidentes/mes», tiempos y porcentajes del documento original son **líneas base y objetivos en la propuesta**, no mediciones acreditadas de SYSD. No presentar ahorros/SLA cumplidos como hechos sin datos de tickets, horas y servicios.

## Estado verificado hasta esta fecha
- Protocolo capa 1: `protocolos/SYSD_PROTOCOLO_10_HABILIDADES_20261207.md` en rama de prueba.
- Motor de pruebas: `operaciones/validacion_protocolo_fase2.py` y workflow `.github/workflows/sysd-protocolo-fase2.yml` en `sysd-validacion-fase2-20261207`.
- GitHub Actions corrida **47951127729**: completada con éxito para el **simulador** (60 checks A–F de diez perfiles). No incluye ejecución ni edición de skills Gemini.
- Escritura persistente de las 10 skills Gemini: **NO VERIFICADA / BLOQUEADA según reporte de Gemini** (skills:update_skill no disponible en su turno).
- Nuevas capacidades H1–H10 en infraestructura: **DOCUMENTADAS COMO REFERENCIA, NO INSTALADAS NI DESPLEGADAS**.
- `main` sin modificar por esta actividad. Ningún gasto o acción externa autorizada.

## Puerta de promoción
Para declarar «SEGUNDA CAPA OPERATIVA», verificar inventario real de herramientas y activos, conectar entorno de prueba, correr pruebas específicas de cada H con logs/artefactos e identidad del ejecutor, aprobar permisos mínimos, demostrar que sobrevive una sesión y obtener autorización explícita de Dirección antes de cambios productivos. Si falta evidencia: **APROBADA COMO REFERENCIA / PENDIENTE DE IMPLEMENTACIÓN**.
