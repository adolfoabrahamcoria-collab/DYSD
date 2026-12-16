#!/usr/bin/env python3
"""Tablero comercial verificable SYSD: solo metadatos PUBLICOS de comercios.

No efectua comunicaciones, no registra datos de clientes ni cambia estados
a contactado/venta sin verificacion privada fuera de GitHub.
"""
import argparse
import json
from pathlib import Path
from urllib.parse import urlparse

ORIGEN = Path(__file__).with_name("prospectos.json")
ESTADOS = ("IDENTIFICADO", "CONTACTADO", "RESPONDIO", "COTIZADO", "VENTA")

def validar(registro):
    if not isinstance(registro, dict) or not isinstance(registro.get("prospectos"), list):
        raise ValueError("Estructura comercial incorrecta")
    vistos, nombres = set(), set()
    for p in registro["prospectos"]:
        if not isinstance(p, dict):
            raise ValueError("Prospecto invalido")
        campos = ("id", "nombre", "sector", "zona", "fuente_url", "propuesta")
        if any(not isinstance(p.get(k), str) or not p[k].strip() for k in campos):
            raise ValueError("Faltan campos publicos obligatorios")
        ident = p["id"].strip()
        nombre = p["nombre"].strip().casefold()
        if ident in vistos or nombre in nombres:
            raise ValueError("Prospecto duplicado")
        vistos.add(ident)
        nombres.add(nombre)
        u = urlparse(p["fuente_url"])
        if u.scheme != "https" or not u.netloc or u.username or u.password:
            raise ValueError("Fuente no permitida")
        if p.get("estado") not in ESTADOS:
            raise ValueError("Estado comercial invalido")
        # Este archivo es publico: las gestiones reales SOLO viven en registro privado.
        if p["estado"] != "IDENTIFICADO":
            raise ValueError("No publicar contactos, respuestas, cotizaciones o ventas")
        if not isinstance(p.get("fuente_primaria_verificada"), bool):
            raise ValueError("Origen no clasificado")
        fecha = p.get("fecha_verificacion")
        if p["fuente_primaria_verificada"] and (
            not isinstance(fecha, str) or len(fecha) != 10):
            raise ValueError("Fuente primaria sin fecha")
        if not p["fuente_primaria_verificada"] and fecha is not None:
            raise ValueError("Fecha de verificacion no sustentada")
        telefono = p.get("telefono_publico")
        if telefono is not None and (not isinstance(telefono, str)
                                    or not all(c.isdigit() or c in " +-()" for c in telefono)):
            raise ValueError("Telefono comercial invalido")
    return registro

def generar(registro):
    datos = validar(registro)
    ps = datos["prospectos"]
    verificados = [p for p in ps if p["fuente_primaria_verificada"]]
    texto = [
        "# SYSD — Tablero comercial COM-001",
        "",
        "Fecha de corte: " + datos["fecha_revision"],
        "Presupuesto de la mision: $0. Sin envios ni contrataciones.",
        "",
        "## Indicadores sustentados",
        "- Prospectos publicados identificados: " + str(len(ps)),
        "- Con fuente primaria comprobada: " + str(len(verificados)),
        "- Por corroborar en fuente primaria: " + str(len(ps)-len(verificados)),
        "- Contactos efectuados en esta mision: 0 (sin evidencia)",
        "- Respuestas, cotizaciones, ventas: 0 (sin evidencia)",
        "",
        "## Prioridad de seguimiento, SIN ENVIO",
    ]
    for p in verificados:
        texto.append("- **" + p["nombre"] + "** — " + p["sector"] +
                     ". Fuente: " + p["fuente_url"] +
                     ". Canal comercial publicado: " + (p["telefono_publico"] or "no identificado") +
                     ". Posible oferta: " + p["propuesta"] + ".")
    texto += [
        "",
        "## Mensaje comercial borrador (NO ENVIADO)",
        "Buen día, soy Abraham de SYSD – Soporte e IA Sol Ligero, en Puruándiro. "
        "Brindamos soporte y mantenimiento a computadoras y celulares, y diseño gráfico. "
        "¿Con quién podríamos compartir una presentación breve de nuestros servicios, sin compromiso?",
        "",
        "## Barreras de seguridad",
        "Una fuente web no prueba interés, necesidad ni autorización de contacto. "
        "El archivo público conserva a todos los negocios en IDENTIFICADO. "
        "No publicar teléfonos de personas, datos de clientes, historiales de contacto "
        "ni estados de ventas. Para acreditar una venta se necesita evidencia privada y aprobación.",
        ""
    ]
    return "\n".join(texto)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entrada", type=Path, default=ORIGEN)
    ap.add_argument("--salida", type=Path, default=Path("salida_comercial"))
    args = ap.parse_args()
    registro = json.loads(args.entrada.read_text(encoding="utf-8"))
    reporte = generar(registro)
    args.salida.mkdir(parents=True, exist_ok=True)
    (args.salida / "tablero.md").write_text(reporte, encoding="utf-8")
    print(json.dumps({"prospectos":len(registro["prospectos"]),
                      "fuente_primaria":sum(p["fuente_primaria_verificada"]
                       for p in registro["prospectos"]),
                      "contactados":0,"ventas":0}, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
