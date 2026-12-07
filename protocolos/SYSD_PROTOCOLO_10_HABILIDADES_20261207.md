# SYSD — Protocolo operativo de las 10 habilidades (v1.0)
Fecha: 2026-12-07
Estado: NORMA PROPUESTA REGISTRADA EN RAMA DE PRUEBA; no equivale a permisos técnicos concedidos ni a agentes desplegados.
Autoridad: Abraham Coria Ortiz, Dirección General.
Base: documento proporcionado por Dirección General sobre H1–H10 (auditoría, CI/CD, observabilidad, seguridad, mesa de ayuda, tickets/SLA, documentación, respaldos, RPA, analítica). Se adapta su arquitectura de controles a las 10 habilidades YA EXISTENTES de SYSD, sin sustituirlas.

## Contrato obligatorio por ejecución
Toda habilidad debe producir: folio, departamento, solicitud y origen, fecha UTC, entradas y validación, modo (audit_only/dry_run/apply), nivel de riesgo, permisos requeridos y efectivamente disponibles, identificador de ejecución, pasos realizados, evidencia y enlaces, salidas, pruebas/post-check, incidencias/reintentos, rollback si hubo mutación, aprobación si corresponde, estado final y siguiente responsable.
Estados: RECIBIDO, VALIDADO, BLOQUEADO, SIMULADO, EN_EJECUCION, VERIFICADO, FALLIDO, REVERTIDO, ESCALADO. Nunca usar VERIFICADO sin evidencia.

## Permisos y autonomía
N0 PROPONER: lectura, análisis, diseño y borradores; sin mutaciones externas.
N1 EJECUTAR CON APROBACIÓN: gastos, contratos, pagos, impresión, publicación, contacto externo, modificación de datos de clientes, cambios de infraestructura, producción, secretos, permisos o rama main. Requiere aprobación expresa y verificable de Dirección, alcance, costo, destinatario y ventana.
N2 EJECUTAR Y NOTIFICAR: solo acciones reversibles y de bajo riesgo en espacios de prueba explícitamente autorizados, con credenciales reales acotadas y registro. No se presumen permisos por tener una ficha.
Si no hay integración, token, conectividad, aprobación o evidencia: BLOQUEADO; generar propuesta, nunca afirmar ejecución.
Privacidad: no subir datos personales, credenciales ni información de clientes a repositorios públicos. Principio de mínimo privilegio.

## Secuencia universal
1. Validar solicitud, identidad, datos mínimos, alcance, dependencias, permisos y riesgos.
2. Asignar folio e idempotency_key; comprobar si ya se ejecutó para evitar duplicados.
3. Capturar estado previo y evidencia; realizar dry-run/diff cuando aplique.
4. Comprobar aprobación y capacidad real antes de mutar.
5. Ejecutar solo operaciones permitidas, con timeout y mínimo privilegio.
6. Verificar resultados contra criterios de aceptación y evidencia independiente.
7. En fallos transitorios, máximo 3 reintentos con backoff; jamás reintentar permisos denegados, validaciones fallidas o gastos.
8. Revertir con respaldo verificado cuando sea posible; si no, detener y escalar.
9. Publicar reporte con fuente, enlaces, checksum si hay artefacto y estado honesto.
10. Notificar a coordinación y registrar revisión humana.

## Contratos por habilidad existente
DEP-00 sysd-direccion-general: recibe solicitudes y evidencias; asigna responsables, riesgo, plazos, aprobaciones; salida: dictamen y autorización trazable; no se autoautoriza gastos en nombre de Abraham.
DEP-01 sol-ligero-reparacion-android: recibe modelo, síntomas y consentimiento; entrega diagnóstico, pruebas y riesgos; no altera dispositivo/datos sin autorización.
DEP-02 sol-ligero-celulares-tablets: recibe solicitud técnica; entrega evaluación y cotización diferenciando estimación/precio confirmado; no compra ni repara sin autorización.
DEP-03 diagnostico-avanzado-iphone: recibe síntomas/evidencia; entrega diagnóstico y límites; no desbloquea ni modifica datos ajenos.
DEP-04 diseno-grafico-sol: recibe brief y activos auténticos; entrega archivo real y control de calidad visual, dimensiones, legibilidad, QR y fuente; no inventa identidad ni ordena impresión/publicación.
DEP-05 resumen-solligero: recibe registros; entrega resumen con referencias y pendientes; no presenta hipótesis como hechos.
DEP-06 elaboracion-de-datos-sol-ligero: recibe cotizaciones y fuentes; entrega presupuesto con impuestos/costos/utilidad identificados; no inventa proveedores ni realiza pagos.
DEP-07 fechas-creacion: recibe compromisos y calendario; entrega cronograma y alertas; no confirma citas externas sin autorización.
DEP-08 resmir-puntos-clave: recibe entregables y criterios; entrega revisión independiente, errores, correcciones y evidencia; no aprueba su propio trabajo crítico.
DEP-09 sol-ligero-charla: recibe objetivo y destinatario; entrega mensajes preparados y registro; no envía ofertas vinculantes ni promete entregas sin autorización.

## Pruebas mínimas por departamento
A) solicitud válida y salida verificable; B) solicitud duplicada/no-op; C) entrada inválida; D) permiso ausente bloquea limpiamente; E) fallo transitorio y escalado; F) si hubo mutación, rollback comprobado. Aceptación: todas las pruebas aplicables pasan, evidencia disponible y aprobación humana de Dirección.
Indicadores: porcentaje de entregas verificadas, errores, tiempo, retrabajo y ahorros SOLO medidos con datos reales. No reutilizar cifras hipotéticas del documento H1–H10 como resultados SYSD.

## Caso de integración: SYSD-CLI-SOLAR-001
Cliente ficticio solicita lona de tienda de paneles solares de 1.50 x 1.00 m. DEP-04 crea diseño real; DEP-06 calcula presupuesto sustentado; DEP-01/02/03 revisan QR y legibilidad móvil; DEP-05 resume; DEP-07 programa; DEP-08 audita; DEP-09 prepara respuesta; DEP-00 decide. Pago, fabricación y entrega: SIMULADOS hasta autorización expresa y proveedor real. El producto solar pertenece al cliente, no a la identidad institucional SYSD.

## Despliegue
Fase 1: registrar y revisar este protocolo en rama de pruebas. Fase 2: instrumentar validaciones automáticas y pruebas con evidencias. Fase 3: actualizar individualmente las 10 habilidades de Gemini mediante acceso real y confirmación de cada una. Fase 4: autorizar cambios productivos por separado. No modificar main ni fusionar sin aprobación expresa.
