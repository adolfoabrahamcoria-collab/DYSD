# Buzón interno de SYSD

El buzón usa los diez departamentos: direccion, android, moviles, iphone, diseno, resumen, datos, fechas, puntos y charla.

El programa operaciones/buzon.py valida y enruta JSON guardados en buzon/entradas/. Cada mensaje incluye id, de, para, asunto, texto, fecha ISO 8601 (con zona) y opcionalmente responde_a. Detecta duplicados por contenido aunque cambie el ID o la fecha.

El workflow corre al cambiar mensajes, programa o pruebas. Guarda resultados en artefactos de GitHub Actions, sin escribir al repositorio, contratar APIs ni producir respuestas ficticias. PENDIENTE_TRABAJO significa recibido, no ejecutado. Es distinto del script sysd_autonomo/bus.py de la rama de pruebas.

El repositorio es público: no guardar datos personales de clientes, teléfonos, contraseñas ni secretos.

Comandos: python3 operaciones/buzon.py enviar mensaje.json y python3 operaciones/buzon.py procesar.


## Ejecución de Qwen y registro de respuestas

El workflow `.github/workflows/sysd-atender-buzon.yml` procesa como máximo una tarea por ejecución. Qwen trabaja con permisos de solo lectura y guarda un artefacto en GitHub Actions. Un segundo trabajo separado tiene `contents: write` exclusivamente para registrar respuestas autorizadas en `buzon/respuestas/`.

**La respuesta solo se registra públicamente si** el JSON original incluye `"autorizar_registro_publico": true` y `"datos_clientes": false`, el modelo entrega una respuesta que supera el control básico de formato y el estado es `PENDIENTE_REVISION_HUMANA`. De lo contrario, el resultado permanece solo en el artefacto temporal.

La respuesta registrada no significa que haya sido revisada o aprobada. No se publican automáticamente datos de clientes ni se modifican teléfonos, cotizaciones o sistemas externos.

El flujo se activa con cambios en `buzon/entradas/**` de la rama `main` o mediante una ejecución manual con `mensaje_id`. El registro en `buzon/respuestas/` no dispara otra ejecución, evitando un ciclo de mensajes.
