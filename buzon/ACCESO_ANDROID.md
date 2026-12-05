# SYSD — Acceso a los departamentos desde Android

**Abrir ventanilla:** https://github.com/adolfoabrahamcoria-collab/DYSD/actions/workflows/sysd-ventanilla.yml

1. Inicia sesión en tu cuenta de GitHub desde Chrome en el teléfono.
2. Abre **SYSD - Hablar con un departamento** y toca **Run workflow**.
3. Selecciona uno de los diez departamentos; escribe una orden concreta en **mensaje** y pulsa **Run workflow**.
4. Cuando finalice la ejecución, abre la corrida y consulta su **Summary**, donde aparece la respuesta de Qwen.
5. También puedes abrir **Artifacts** para descargar respuesta-sysd-N, que contiene el archivo JSON.

**Avisos:** no es un chat instantáneo. Cada consulta inicia un proceso en GitHub Actions y puede tardar mientras prepara Qwen; no tiene memoria conversacional automática entre consultas. Los diez nombres son roles atendidos por un modelo Qwen, no diez modelos independientes. Respuestas sujetas a revisión humana: la IA no repara teléfonos ni publica por sí sola.

**Privacidad:** este repositorio es público y los resúmenes pueden ser visibles. No escribas nombres, números, contraseñas, historiales, fotografías ni datos identificables de clientes. Para asuntos confidenciales, no utilices esta ventanilla.

**Costos:** no usa API de pago, pero consume recursos de GitHub Actions dentro de los límites y condiciones de tu cuenta. No activa facturación ni compra suscripciones.

**Atajo:** guarda el enlace anterior en la pantalla principal de tu Android desde Chrome → menú ⋮ → **Agregar a pantalla principal**.
