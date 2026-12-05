# Buzón interno de SYSD

El buzón usa los diez departamentos: direccion, android, moviles, iphone, diseno, resumen, datos, fechas, puntos y charla.

El programa operaciones/buzon.py valida y enruta JSON guardados en buzon/entradas/. Cada mensaje incluye id, de, para, asunto, texto, fecha ISO 8601 (con zona) y opcionalmente responde_a. Detecta duplicados por contenido aunque cambie el ID o la fecha.

El workflow corre al cambiar mensajes, programa o pruebas. Guarda resultados en artefactos de GitHub Actions, sin escribir al repositorio, contratar APIs ni producir respuestas ficticias. PENDIENTE_TRABAJO significa recibido, no ejecutado. Es distinto del script sysd_autonomo/bus.py de la rama de pruebas.

El repositorio es público: no guardar datos personales de clientes, teléfonos, contraseñas ni secretos.

Comandos: python3 operaciones/buzon.py enviar mensaje.json y python3 operaciones/buzon.py procesar.
