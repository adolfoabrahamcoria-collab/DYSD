# SYSD — Seguridad de la ventanilla de GitHub Actions

**Repositorio público:** `adolfoabrahamcoria-collab/DYSD`.

## Antes de enviar una tarea desde Android

- **El contenido del formulario de `workflow_dispatch` puede quedar expuesto en la página pública de la corrida desde el momento del envío**, antes de que se ejecute el validador.
- No escribir nombres de clientes, correos, teléfonos, domicilios, números de serie identificables, contraseñas, códigos de verificación, tokens ni datos privados.
- Utilizar únicamente tareas internas ficticias o completamente despersonalizadas.
- La casilla de confirmación debe estar explícitamente activada; el script `entrada_movil.py` exige `CONFIRMADO == "true"`.
- El escáner de patrones de `buzon.py` es incompleto y **no previene que una entrada sensible ya quede visible en el historial de la ejecución**.

## Si se envió información privada por accidente

1. En GitHub, entrar a **Actions**, localizar la corrida y usar su menú de opciones para **Delete workflow run** cuando exista ese permiso.
2. Si se expuso una contraseña o un token, **revocarlo o rotarlo inmediatamente** en su proveedor y revisar los accesos recientes.
3. Si se expusieron datos de una persona, contactar al responsable de privacidad de SYSD para evaluar notificación y corrección.
4. Si el contenido también se guardó en archivos del repositorio, retirarlo del historial público requiere un procedimiento adicional. Borrar la corrida **no** revierte copias, capturas o descargas ya realizadas.
5. No publicar en el buzón una descripción textual del dato filtrado. Registrar solo un incidente con un identificador neutro.

## Alcance de la implementación

- La ventanilla con botón **Run workflow** se podrá usar desde la interfaz cuando el workflow forme parte de la rama predeterminada `main`. En esta rama de pruebas solo se ha validado el código y el flujo con pruebas automatizadas; **no se ha probado el recorrido completo desde Android hasta Qwen**.
- `operaciones/publicar_cambios.sh` obtiene el estado remoto, vuelve a generar `coordinacion/estado.json` y reintenta hasta cuatro veces las escrituras que coincidan con otras.
- El flujo `sysd-atender-buzon.yml` registra respuestas y recalcula el estado cuando se obtiene evidencia.
- `sysd-estado.yml` atiende cambios en `buzon/**` pero **no** vigila cambios en `coordinacion/estado.json`; así se evita un bucle por esa ruta.
- **No fusionar a `main` sin aprobación de Dirección General**.
