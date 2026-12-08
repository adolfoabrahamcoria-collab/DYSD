#!/usr/bin/env python3
"""Control preventivo de Diseño Gráfico SYSD, sin servicios de pago.

Audita el SVG generado por la cartera y el entregable de diseño COM-002.
Un workflow que termina sin errores NO convierte un diseño en apto para publicar.
"""
import importlib.util
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "operaciones" / "cartera_departamental.py"
MISSION = ROOT / "operaciones" / "mision_independiente_002.json"
SERVICIOS_OFICIALES = (
    "Soporte técnico",
    "Reparación de computadoras",
    "Informática",
    "Telefonía móvil",
    "Inteligencia artificial",
    "Diseño gráfico",
)
LOGOTIPO_OFICIAL = ROOT / "assets" / "referencia-identidad-sol-ligero.png"
SVG_NS = "{http://www.w3.org/2000/svg}"

def codigo():
    spec = importlib.util.spec_from_file_location("cartera_departamental_sysd", SOURCE)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo

def informe():
    m = json.loads(MISSION.read_text(encoding="utf-8"))
    mod = codigo()
    pieza = mod.lona()
    raiz = ET.fromstring(pieza)
    textos = [e.text or "" for e in raiz.iter(SVG_NS + "text")]
    etiquetas = " ".join(textos)
    referencias_imagen = [e for e in raiz.iter(SVG_NS + "image")]
    # La presencia de un PNG en disco NO acredita por sí sola que el SVG
    # incorpore el emblema auténtico; verificar referencia/identidad es manual.
    comprobaciones = {
        "svg_parseable": raiz.tag == SVG_NS + "svg",
        "medidas_finales_80x40_y_sangrado_15mm": (
            raiz.get("width") == "830mm"
            and raiz.get("height") == "430mm"
            and raiz.get("data-trim-mm") == "800x400"
            and raiz.get("data-bleed-mm") == "15"
        ),
        "seis_servicios_exactos": (
            tuple(mod.SERVICIOS) == SERVICIOS_OFICIALES
            and all(s in textos for s in SERVICIOS_OFICIALES)
        ),
        "identidad_escrita": "SYSD" in textos and "Soporte e IA Sol Ligero" in textos,
        "lema_y_ubicacion": m["lema"] in textos and m["ubicacion"] in textos,
        "contacto_institucional": m["whatsapp_institucional"] in etiquetas,
        "sin_servicios_solares": not any(
            palabra in pieza.lower() for palabra in ("panel solar", "energía solar", "energia solar")
        ),
        "emblema_aprobado_integrado": LOGOTIPO_OFICIAL.exists() and bool(referencias_imagen)
        and False,  # sin cotejo del archivo real con la identidad aprobada NO se acredita
        "revision_visual_humana": False,
        "aprobacion_de_direccion": False,
    }
    if len(textos) != len(SERVICIOS_OFICIALES) + 5:
        # 5 rotulos: SYSD, subtitulo, lema, ubicacion y contacto.
        comprobaciones["estructura_de_rotulos"] = False
    else:
        comprobaciones["estructura_de_rotulos"] = True
    basicos = ["svg_parseable", "medidas_finales_80x40_y_sangrado_15mm",
               "seis_servicios_exactos", "identidad_escrita",
               "lema_y_ubicacion", "contacto_institucional", "sin_servicios_solares", "estructura_de_rotulos"]
    salida = {
        "folio": "SYSD-QA-001-20261205",
        "departamento": "diseno",
        "pieza": "Lona SYSD 80x40 cm, generado SVG",
        "controles": comprobaciones,
        "controles_basicos_ok": all(comprobaciones[x] for x in basicos),
        "estado": "LISTO_PARA_PUBLICAR" if all(comprobaciones.values()) else "BLOQUEADO_PARA_PUBLICAR_O_IMPRIMIR",
        "faltantes": [k for k, ok in comprobaciones.items() if not ok],
        "revision": "Automática de contenido y dimensiones; NO sustituye inspección visual",
        "siguiente_accion": "Integrar logo oficial comprobado y contacto, inspeccionar render y aprobar diseño antes de imprimir",
    }
    return salida

def main():
    salida = ROOT / "salida_qa_diseno"
    salida.mkdir(exist_ok=True)
    resultado = informe()
    (salida / "auditoria.json").write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"estado": resultado["estado"],
                      "basicos_ok": resultado["controles_basicos_ok"],
                      "faltantes": resultado["faltantes"]}, ensure_ascii=False))
    if not resultado["controles_basicos_ok"]:
        raise SystemExit("Error en los controles técnicos básicos")
    if resultado["estado"] == "LISTO_PARA_PUBLICAR":
        raise SystemExit("Error: una máquina no puede autootorgar aprobación visual y humana")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
