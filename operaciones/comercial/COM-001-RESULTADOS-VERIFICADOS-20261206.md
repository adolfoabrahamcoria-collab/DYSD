# SYSD — Resultados técnicos y comerciales comprobados (6 diciembre 2026)

**Responsable:** Sol Ligero (ChatGPT), supervisión operativa por instrucciones de Dirección General.
**Proyecto:** SYSD – Soporte e IA Sol Ligero, Puruándiro, Michoacán.
**Presupuesto adicional:** $0. **Rama:** sysd-piloto-10-departamentos-20261205. **Main:** sin cambios.

## Resultado 1: panel de prospectos reproducible
- Se creó `operaciones/comercial/prospectos.json` con seis negocios publicados (cuatro de la cartera original y dos añadidos el 6 de diciembre).
- Dos registros se cotejaron directamente con sus páginas comerciales: Hotel Don Julio (https://hoteldonjulio.com/) y Comercial Puruándiro (https://comercialpuruandiro.com/InfoComercial/Nosotros.php).
- Programa ejecutable: `operaciones/comercial/gestion.py`; genera `salida_comercial/tablero.md` con prospectos, fuentes, indicadores y borrador no enviado.
- Pruebas automáticas: `tests/test_gestion_comercial.py`, **5/5 aprobadas** (estructura, duplicados, URL, estados de venta no demostrada y contenido).
- GitHub Actions: https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47685059289, conclusión **success**. Artefacto de tablero: https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47685059289/artifacts/16002652289 (caduca según política del flujo).
- **Límite:** no se ha enviado ningún mensaje ni celebrado contrato atribuible a este panel.

## Resultado 2: nueva corrida de diez departamentos
- Se actualizó `operaciones/mision_independiente_002.json` al folio **SYSD-COM-002-R2-20261206** y se ajustó `operaciones/mision_independiente_002.py` para reportar las 6 oportunidades identificadas y 2 con fuente primaria.
- Github Actions separó diez trabajos: Dirección, Android, Móviles, iPhone, Diseño, Resumen, Datos, Fechas, Puntos clave y Charla.
- Evidencia de los **diez jobs completados en success**: https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47685183225.
- La auditoría gráfica ejecutada con la actualización también terminó **success** en su comprobación técnica; no equivale a aprobación de impresión.
- Los diez archivos son entregables estructurados por reglas de Python, **no diez modelos inteligentes autónomos**; no realizaron publicidad o mensajes externos.

## Resultado 3: flujo de IA externa con presupuesto cero
- Se corrigió el workflow de la rama piloto `.github/workflows/sysd-ia-diaria.yml` para ejecutar solo una guardia sin API pagada cuando se modifica el propio workflow.
- Verificación: https://github.com/adolfoabrahamcoria-collab/DYSD/actions/runs/47685140461, **success**.
- Corridas antiguas en error siguen en historial. No se ha demostrado que desaparezcan fallos de todos los demás flujos.

## Indicadores de negocio
- Prospectos localizados: **6**.
- Con fuentes primarias verificadas el 6 de diciembre: **2**.
- Otros por revalidar: **4**.
- Contactados en estas jornadas: **0**.
- Respuestas comerciales: **0**.
- Cotizaciones: **0**.
- Ventas: **0**.
- Ingresos comprobables atribuibles a COM-001 / COM-002 R2: **$0**.
- Ninguna acción en sistemas de clientes ni comunicación externa.

## Siguiente decisión de Dirección General
Autorizar a quién ofrecer formalmente nuestros servicios y mediante qué canal, después de confirmar que dicho negocio acepta este tipo de propuestas. El contacto debe ser individual, cortés, sin insistencia y sin publicar detalles personales. En paralelo continuar controles de calidad y revisar por separado la integración a producción/main; ninguna fusión hecha.
