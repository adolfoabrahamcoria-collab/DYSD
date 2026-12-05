# SYSD Autónomo 1.0 — estado comprobable

Repositorio de **SYSD – Soporte e IA Sol Ligero**, Puruándiro, Michoacán. Proyecto experimental de diez departamentos técnicos. Su objetivo es producir resultados verificables sin publicar datos de clientes ni generar gastos.

## Estado actualizado: 5 de diciembre de 2026

- **Infraestructura en nube:** GitHub Actions ejecuta tareas sin requerir el teléfono encendido.
- **Qwen3-0.6B, sin API externa:** primera ejecución terminada correctamente el 5-dic-2026 (GitHub Actions [47501986574](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47501986574)); el artefacto se generó, pero se detectó texto de arranque y razonamiento mezclado con las respuestas. Por ello **la calidad no está aprobada**.
- **Segunda prueba de control de calidad:** terminó con fallo ([47502859490](https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47502859490)): 0 de 10 salidas superaron los filtros. Se requiere depurar la extracción de la respuesta antes de automatizar el piloto.
- **Código:** [operaciones/modelo_local.py](operaciones/modelo_local.py). **Workflow:** [.github/workflows/sysd-modelo-local.yml](.github/workflows/sysd-modelo-local.yml).
- **Otros motores:** rama `sysd-prueba-autonoma` incluye scripts deterministas y experimentos con Gemini. No equivale a diez agentes inteligentes autónomos en producción.
- **Seguridad y costos:** mantener el piloto en revisión humana, sin publicación automática ni llamadas de API de pago.

## Alcance real

La infraestructura está en pruebas. No se afirma autonomía de producción de los diez departamentos ni comunicación directa entre Gemini, Claude y ChatGPT.

El archivo `probar-procesafor.yml` en raíz **no es un workflow válido de GitHub Actions por ubicación**; los workflows ejecutables se colocan en `.github/workflows/`.
