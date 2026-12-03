# DEP-04 — Diseño Gráfico en nube

La orden se registra en sysd_autonomo/orden_diseno.json en esta rama. Una modificación
de la orden desencadena el workflow SYSD Diseño gráfico nube. Ejecuta pruebas,
renderiza un SVG a escala física y registra folio, dimensiones, estado y SHA-256
en registro.json. Descarga ambos archivos desde Actions > ejecución > Artifacts.
No se publica ni imprime. No usa una API de generación de imágenes.
El ejemplo DIS-001 es horizontal 80 x 40 cm provisional. Para otro diseño de lona
puede modificarse el tamaño (dentro de los límites de la plantilla) y contacto.
No se incorporó el logotipo oficial porque no está en el árbol de esta rama.
El arte es un borrador, no una pieza final aprobada.
Gemini chat puede preparar la orden JSON; Sol Ligero la registra en GitHub.
No existe sincronización automática desde el chat de Gemini. No incluir datos
privados ni credenciales: el repositorio es público.
Los demás departamentos conservan sus flujos. El caso coordinado usa selección
determinista de roles, y aún requiere prueba real contra Gemini en una ejecución
autorizada. Esta entrega no llama a la API de Gemini ni modifica main.
