# SYSD — Integración segura en revisión (5 de diciembre de 2026)

**Responsable de aprobación:** Dirección General de SYSD.
**Estado:** preparación, sin fusión con `main`.

## Arquitectura de la propuesta

- `main`: código de producción; **los nuevos workflows no guardan entradas ni respuestas aquí**.
- `sysd-datos`: rama separada para `buzon/entradas`, `buzon/respuestas`, `buzon/errores`, `buzon/revisiones` y `coordinacion/estado.json`. Se creó desde `main` para preservar los datos existentes.
- `sysd-integracion-segura-20261205`: reúne cambios de PR #1 (buzón) y PR #2 (extractor Qwen), sin fusionar a `main`.
- `operaciones/publicar_cambios.sh`: rechaza expresamente toda rama distinta de `sysd-datos`, ejecuta código desde el checkout confiable y mantiene el trabajo de datos en un worktree temporal, con recuperación ante conflictos Git.
- `sysd-entrada-movil.yml`: formulario de tareas públicas; al guardarlas, intenta solicitar procesamiento por `workflow_dispatch` y **no** mediante un push a `main`.
- `sysd-atender-buzon.yml`: lee tareas persistidas de `sysd-datos`, usa Qwen local sin API y registra resultados para revisión humana. Al fallar puede abrir un Issue sin texto privado.
- `sysd-estado.yml`: actualiza el estado público por cron o manualmente, sin escuchar cambios en su propio archivo.
- `sysd-una-prueba-qwen.yml`: solo activación manual. Una prueba real previa del extractor revisado dio 1/1 en formato, **no** en calidad semántica.

## Límites y condiciones de aprobación

1. **No se ha probado el ciclo completo** desde el formulario Android hasta Qwen con la nueva separación de ramas. La interfaz `workflow_dispatch` requiere que el YAML exista en la rama predeterminada.
2. **No introducir datos de clientes ni secretos.** Los inputs del formulario de Actions quedan expuestos antes de su filtro. El repositorio es público.
3. **Qwen3-0.6B no aprueba diagnósticos por sí mismo**: en la prueba real 1/1 de formato hubo una observación técnica equivocada; revisión humana necesaria.
4. Las versiones de `llama.cpp` y el checksum de Qwen GGUF están fijados en los workflows pertinentes.
5. Los otros workflows heredados pueden producir fallos independientes; cualquier fallo pendiente debe documentarse y corregirse por separado.
6. La rama de integración **no** concede autorización de fusionar `main`, de mover datos privados ni de gastar en APIs.

## Pruebas y evidencia

- PR #1: 38 pruebas aprobadas en su corrida original.
- PR #2: 16 pruebas aprobadas; Qwen real posteriormente pasó el filtro de formato 1/1.
- La nueva rama de integración ejecuta todas las pruebas juntas desde `.github/workflows/sysd-integracion-ci.yml`, incluidas colisiones Git y bloqueos de escritura a `main`.
- El resultado final debe comprobarse en el registro de GitHub Actions de esta rama, no inferirse sumando las cifras anteriores.

## Fases pendientes

Revisar PR de integración; verificar límites de permisos y comportamiento de `sysd-datos`; después de autorización explícita de Dirección General y fusión de código, probar una tarea interna ficticia Android → sysd-datos → Qwen → sysd-datos → estado.json → revisión humana.

**No declarar autonomía plena ni producción final antes de esa evidencia.**
