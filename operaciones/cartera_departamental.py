"""SYSD: cartera interna reproducible sin API; los resultados nunca se publican a clientes."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

EMPRESA = "SYSD – Soporte e IA Sol Ligero"
LEMA = "Tu equipo en buenas manos"
LUGAR = "Puruándiro, Michoacán"
FUNDACION = "2026-09-01"
SERVICIOS = ("Reparación de celulares", "Computadoras", "Soporte técnico",
             "Inteligencia artificial", "Diseño gráfico")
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
    # Pieza editable real; tipografía vectorial, sin inventar un emblema.
    # Validar dimensiones, fuentes y añadir el emblema oficial antes de imprimir.
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="800mm" height="400mm" viewBox="0 0 1600 800">',
           '<rect width="1600" height="800" fill="#f6ebd8"/>',
           '<rect x="24" y="24" width="1552" height="752" rx="26" fill="none" stroke="#b48944" stroke-width="5"/>',
           '<g font-family="sans-serif" fill="#452e20" text-anchor="middle">',
           '<text x="800" y="155" font-weight="bold" font-size="132">SYSD</text>',
           '<text x="800" y="228" font-size="54">Soporte e IA Sol Ligero</text>',
           '<text x="800" y="305" font-size="44">' + escape(LEMA) + '</text>',
           '<path d="M150 345 H1450" stroke="#b48944" stroke-width="5"/>']
    for i, servicio in enumerate(SERVICIOS):
        out.append(f'<text x="800" y="{405+i*56}" font-size="40">{escape(servicio)}</text>')
    out.extend(['<text x="800" y="745" font-size="32">' + escape(LUGAR) + '</text>', '</g></svg>'])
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
        return texto("Resumen institucional", f"{EMPRESA}, en {LUGAR}. Servicios: " +
                     ", ".join(SERVICIOS) + ". Lema: " + LEMA + ".")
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
        import xml.etree.ElementTree as ET
        raiz = ET.fromstring(contenido)
        if raiz.get("width") != "800mm" or raiz.get("height") != "400mm":
            raise ValueError("dimensiones incorrectas")
        if any(x not in contenido for x in SERVICIOS):
            raise ValueError("servicios incompletos")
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
