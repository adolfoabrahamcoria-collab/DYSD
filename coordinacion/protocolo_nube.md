# SYSD — Protocolo unificado 1.0
Los diez departamentos comparten el archivo sysd_autonomo/ordenes_nube.json.
Cada orden tiene id único, departamento DEP-00 a DEP-09, entrada específica,
aprobada, ficticia y publicar=false. El repositorio es público: solo pruebas
ficticias, sin clientes reales, credenciales ni información privada.
El flujo se dispara al registrar cambios en la rama sysd-prueba-autonoma.
Por cada orden aprobada genera una entrega Markdown, JSON y, según corresponda,
SVG (diseño) o CSV (recepción/datos), más manifiesto con hashes SHA-256.
Estados: NO_AUTORIZADA, ERROR, PENDIENTE_REVISION. No equivale a aprobación final.
Descargar resultados desde Actions > SYSD diez departamentos nube unificada > Artifacts.
Los artefactos duran siete días. Las plantillas son deterministas y no llaman a API.
El chat de Gemini puede redactar órdenes; Sol Ligero registra las autorizadas.
No hay sincronización automática desde Gemini chat. El flujo no es un agente continuo.
El schedule existente de main no invoca este lote aún; no se modificó main.
