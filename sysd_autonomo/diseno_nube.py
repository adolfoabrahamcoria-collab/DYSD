"""DEP-04: render vectorial local, sin API, con revisión humana."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree

BASE = Path(__file__).resolve().parent
SERVICIOS = ("Soporte técnico", "Reparación de computadoras", "Informática",
             "Telefonía móvil", "Inteligencia artificial", "Diseño gráfico")

def validar(t):
    if not isinstance(t, dict) or t.get("departamento") != "DEP-04" or t.get("tipo") != "lona":
        raise ValueError("Se requiere orden de lona DEP-04")
    if t.get("aprobada_produccion") is not True or t.get("publicar") is not False:
        raise ValueError("Se requiere autorización de borrador, sin publicación")
    if not re.fullmatch(r"[A-Z0-9-]{1,40}", str(t.get("id", ""))):
        raise ValueError("Folio inválido")
    for k in ("ancho_cm", "alto_cm"):
        if type(t.get(k)) not in (int, float) or not 20 <= t[k] <= 200:
            raise ValueError("Dimensión fuera de rango de 20 a 200 cm")
    if not 0.5 <= t["ancho_cm"]/t["alto_cm"] <= 2.5:
        raise ValueError("Proporción no soportada por esta plantilla")
    contacto = t.get("contacto", "")
    if not isinstance(contacto, str) or len(contacto) > 28 or any(ord(c)<32 for c in contacto):
        raise ValueError("Contacto inválido")
    return t

def render(t):
    t = validar(t)
    w, h = t["ancho_cm"]*10, t["alto_cm"]*10
    # Coordenadas normalizadas; tamaño físico declarado en milímetros.
    vw, vh = 1000, 1000*h/w
    bg, ink, gold = "#F5EDDC", "#54371F", "#9C742F"
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}mm" height="{h:g}mm" viewBox="0 0 {vw:g} {vh:g}">',
             f'<rect width="1000" height="{vh:g}" fill="{bg}"/>',
             f'<rect x="12" y="12" width="976" height="{vh-24:g}" rx="16" fill="none" stroke="{gold}" stroke-width="5"/>']
    def tx(x, y, s, size, color=ink, weight="normal"):
        # Limitar por ancho conservador, evitando recortes en títulos largos.
        size=min(size, 0.9*vw/(max(1,len(s))*0.65))
        parts.append(f'<text x="{x:g}" y="{y:g}" font-family="Arial, DejaVu Sans, sans-serif" font-weight="{weight}" font-size="{size:g}" fill="{color}" text-anchor="middle">{escape(s)}</text>')
    tx(500, vh*.19, "SYSD", min(125,vh*.16), weight="bold")
    tx(500, vh*.29, "Soporte e IA Sol Ligero", min(53,vh*.08), weight="bold")
    tx(500, vh*.37, "Tu equipo en buenas manos", min(42,vh*.065), gold)
    if vh <= 1000:
        for i, s in enumerate(SERVICIOS):
            x=270 if i%2==0 else 730
            size=min(36,vh*.055,415/(len(s)*.65))
            tx(x, vh*(.49+.105*(i//2)), s, size, weight="bold")
    else:
        for i,s in enumerate(SERVICIOS):
            tx(500, vh*(.45+.067*i), s, min(50,vh*.047), weight="bold")
    tx(500,vh*.88,t.get("contacto") or "Contacto pendiente de validar",min(46,vh*.055),weight="bold")
    tx(500,vh*.95,"BORRADOR · NO IMPRIMIR",min(26,vh*.035),gold)
    parts.append("</svg>")
    svg="\n".join(parts)
    ElementTree.fromstring(svg)
    return svg

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--orden",type=Path,default=BASE/"orden_diseno.json")
    p.add_argument("--salida",type=Path,default=BASE/"salida_diseno")
    args=p.parse_args()
    orden=validar(json.loads(args.orden.read_text(encoding="utf-8")))
    svg=render(orden)
    args.salida.mkdir(parents=True,exist_ok=True)
    (args.salida/"lona.svg").write_text(svg,encoding="utf-8")
    resultado={"folio":orden["id"],"departamento":"DEP-04","estado":"PENDIENTE_REVISION",
               "ancho_cm":orden["ancho_cm"],"alto_cm":orden["alto_cm"],
               "archivo":"lona.svg","sha256":hashlib.sha256(svg.encode()).hexdigest(),
               "motor":"Plantilla SVG local; sin API de imágenes",
               "pendientes":["Verificar dimensiones físicas y legibilidad","Incorporar logotipo oficial","Validar contacto y autorizar impresión"]}
    (args.salida/"registro.json").write_text(json.dumps(resultado,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(resultado,ensure_ascii=False))

if __name__=="__main__":
    main()
