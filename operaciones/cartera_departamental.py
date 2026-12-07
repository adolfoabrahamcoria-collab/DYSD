"""SYSD: cartera interna reproducible sin API; los resultados nunca se publican a clientes."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

EMPRESA = "SYSD – Soporte e IA Sol Ligero"
LEMA = "Tu equipo en buenas manos"
LUGAR = "Puruándiro, Michoacán"
FUNDACION = "2026-09-01"
SERVICIOS = ("Soporte técnico", "Reparación de computadoras", "Informática",
             "Telefonía móvil", "Inteligencia artificial", "Diseño gráfico")
NOMBRES = ("Dirección General", "Reparación Android", "Celulares y tablets",
           "Diagnóstico iPhone", "Diseño gráfico", "Resumen Sol Ligero",
           "Elaboración de datos", "Fechas de creación", "Puntos clave", "Sol Ligero Charla")

# Cartera institucional fija; no acepta nombres, contactos ni datos de clientes.
TAREAS = (
    ("DEP-00", "Plan de trabajo", "plan.md"),
    ("DEP-01", "Equipo Android con humedad", "android.md"),
    ("DEP-02", "Ficha de recepción", "recepcion.md"),
    ("DEP-03", "iPhone con humedad", "iphone.md"),
    ("DEP-04", "Lona institucional 80 × 40 cm", "lona.svg"),
    ("DEP-05", "Resumen institucional", "resumen.md"),
    ("DEP-06", "Catálogo institucional", "catalogo.json"),
    ("DEP-07", "Cronología institucional", "cronologia.md"),
    ("DEP-08", "Seguimiento técnico", "seguimiento.md"),
    ("DEP-09", "Organización diaria", "agenda.md"),
)

def texto(titulo, cuerpo):
    return "# " + titulo + "\n\nBORRADOR INTERNO — revisión de Dirección General pendiente.\n\n" + cuerpo + "\n"

def lona():
    """Borrador de lona de 80 x 40 cm con 15 mm de sangrado por lado.

    Recorte: (30,30)-(1630,830) en viewBox. Área segura desde el recorte:
    (90,90)-(1570,770). No apta para impresión hasta incorporar
    emblema oficial, revisar fuentes/color y obtener aprobación humana.
    """
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="830mm" height="430mm" '
        'viewBox="0 0 1660 860" data-trim-mm="800x400" data-bleed-mm="15">',
        '<title>SYSD - lona institucional - borrador sin emblema oficial</title>',
        '<desc>Fondo a sangre. Recorte final a 80 x 40 cm; requiere revisión de imprenta.</desc>',
        '<rect width="1660" height="860" fill="#f6ebd8"/>',
        '<rect x="105" y="97" width="1450" height="666" rx="22" '
        'fill="none" stroke="#b48944" stroke-width="4"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#452e20" text-anchor="middle">',
        '<text x="830" y="230" font-weight="bold" font-size="128">SYSD</text>',
        '<text x="830" y="290" font-size="48">Soporte e IA Sol Ligero</text>',
        '<text x="830" y="345" font-size="35">' + escape(LEMA) + '</text>',
        '<path d="M280 368 H1380" stroke="#b48944" stroke-width="4"/>',
    ]
    for i, servicio in enumerate(SERVICIOS):
        out.append(f'<text x="830" y="{416+i*51}" font-size="39">{escape(servicio)}</text>')
    out.extend([
        '<text x="830" y="726" font-size="30">' + escape(LUGAR) + '</text>',
        '</g></svg>',
    ])
    return "\n".join(out) + "\n"

def entregar(dep):
    if dep == "DEP-00":
        return texto("Plan de trabajo departamental", "\n".join(
            f"- {ident}: {orden}. Revisar {archivo}." for ident, orden, archivo in TAREAS[1:]) +
            "\n\nPrioridad: seguridad, recepción, datos, comunicación y diseño. No aprobar reparaciones, gastos ni publicaciones automáticamente.")
    if dep == "DEP-01":
        return texto("Recepción Android: caso ficticio con humedad",
            "1. No energizar ni conectar cargador al equipo húmedo.\n"
            "2. Registrar únicamente el síntoma reportado y antecedentes.\n"
            "3. Solicitar inspección física por técnico; no abrir ni manipular batería dañada sin procedimiento seguro.\n"
            "4. Causa y mediciones: desconocidas. Cotización pendiente.")
    if dep == "DEP-02":
        return texto("Ficha de recepción de equipo (plantilla vacía)",
            "- Folio interno: ______\n- Tipo y modelo: ______\n- Falla reportada: ______\n"
            "- Estado exterior y accesorios: ______\n- Pruebas autorizadas: ______\n"
            "- Diagnóstico y cotización: pendientes de revisión física.\n"
            "- No registrar datos de clientes en GitHub público.")
    if dep == "DEP-03":
        return texto("Diagnóstico inicial iPhone: caso ficticio con humedad",
            "1. No energizar ni cargar mientras exista sospecha de humedad.\n"
            "2. Inspección por técnico capacitado; proteger Face ID y componentes emparejados.\n"
            "3. No restaurar, borrar ni sustituir piezas sin autorización.\n"
            "4. Causa, mediciones y costo: desconocidos hasta revisión física.")
    if dep == "DEP-04":
        return lona()
    if dep == "DEP-05":
        cuerpo = (f"{EMPRESA}, en {LUGAR}, ofrece " +
                  ", ".join(servicio.lower() for servicio in SERVICIOS[:-1]) +
                  " y " + SERVICIOS[-1].lower() + ".")
        return texto("Resumen institucional", cuerpo)
    if dep == "DEP-06":
        return json.dumps({"empresa": EMPRESA, "ubicacion": LUGAR, "lema": LEMA,
                           "servicios": SERVICIOS, "precios": None,
                           "estado": "BORRADOR_PARA_REVISION"}, ensure_ascii=False, indent=2) + "\n"
    if dep == "DEP-07":
        return texto("Cronología institucional", f"- {FUNDACION}: fundación de {EMPRESA}.\n"
                     "- Las demás fechas requieren evidencia. No atribuir la fundación a un departamento.")
    if dep == "DEP-08":
        return texto("Plantilla de seguimiento", "- REPORTADO: ______\n- OBSERVADO: ______\n"
                     "- COMPROBADO: ______\n- DESCONOCIDO: ______\n- PENDIENTE: ______\n"
                     "- Responsable y autorización: ______")
    if dep == "DEP-09":
        return texto("Organización diaria", "1. Revisar pendientes registrados.\n"
                     "2. Priorizar entregas por seguridad, urgencia y utilidad.\n"
                     "3. Registrar resultado y bloqueo por departamento.\n"
                     "4. Solicitar revisión de Dirección General antes de publicar.")
    raise ValueError("Departamento desconocido")

def validar(dep, contenido):
    """Comprueba invariantes de contenido, no aprobación humana."""
    if not contenido.strip():
        raise ValueError("entregable vacío")
    if dep in ("DEP-01", "DEP-03") and "No energizar" not in contenido:
        raise ValueError("falta medida de seguridad")
    if dep == "DEP-04":
        try:
            raiz = ET.fromstring(contenido)
        except ET.ParseError as exc:
            raise ValueError("SVG mal formado") from exc
        ns = "{http://www.w3.org/2000/svg}"
        if raiz.tag != ns + "svg" or raiz.get("viewBox") != "0 0 1660 860":
            raise ValueError("raíz o escala SVG incorrecta")
        if (raiz.get("width"), raiz.get("height")) != ("830mm", "430mm"):
            raise ValueError("tamaño total con sangrado incorrecto")
        if raiz.get("data-trim-mm") != "800x400" or raiz.get("data-bleed-mm") != "15":
            raise ValueError("medidas de corte o sangrado ausentes")
        # Solo rótulos de texto del grupo visible generado por lona(), no title/desc.
        rotulos = ["".join(e.itertext()).strip() for g in raiz.findall(ns + "g")
                   for e in g.findall(ns + "text")]
        if len(SERVICIOS) != 6 or any(rotulos.count(x) != 1 for x in SERVICIOS):
            raise ValueError("faltan o se duplican rótulos institucionales")
        # Validación técnica, no aprobación visual ni autorización para imprimir.
    if dep == "DEP-05":
        # El conteo se hace sobre el cuerpo, no el título ni el aviso de borrador.
        cuerpo = contenido.rsplit("\n\n", 1)[-1].strip()
        if not 20 <= len(cuerpo.split()) <= 25:
            raise ValueError("resumen fuera del rango de 20 a 25 palabras")
    if dep == "DEP-06":
        ficha = json.loads(contenido)
        if ficha["empresa"] != EMPRESA or ficha["precios"] is not None:
            raise ValueError("datos o precios no autorizados")
    if dep == "DEP-07" and (FUNDACION not in contenido or EMPRESA not in contenido):
        raise ValueError("fecha o entidad incorrecta")

def procesar(destino):
    destino.mkdir(parents=True, exist_ok=True)
    resultados = []
    for i, (dep, orden, archivo) in enumerate(TAREAS):
        item = {"departamento": dep, "nombre": NOMBRES[i], "tarea": orden,
                "existe": True, "corre": False, "validacion_reglas": False,
                "aprobacion_humana": "PENDIENTE", "motor": "reglas Python sin IA externa"}
        try:
            contenido = entregar(dep)
            item["corre"] = True
            validar(dep, contenido)
            ruta = destino / archivo
            ruta.write_text(contenido, encoding="utf-8")
            item.update(validacion_reglas=True, archivo=archivo,
                        sha256=hashlib.sha256(ruta.read_bytes()).hexdigest(),
                        estado="BORRADOR_PARA_REVISION")
        except (ValueError, OSError, KeyError, TypeError) as exc:
            item.update(estado="ERROR", error=type(exc).__name__)
        resultados.append(item)
        print(dep, item["estado"], flush=True)
    informe = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "total": len(resultados),
               "entregables_validos": sum(r["validacion_reglas"] for r in resultados),
               "aprobacion_humana": 0, "departamentos": resultados,
               "nota": "Cartera interna fija; no es autonomía general ni prueba Qwen."}
    (destino / "estado.json").write_text(json.dumps(informe, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    return informe

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=Path, default=Path("salida_cartera"))
    args = p.parse_args()
    resultado = procesar(args.salida)
    raise SystemExit(0 if resultado["entregables_validos"] == 10 else 1)
