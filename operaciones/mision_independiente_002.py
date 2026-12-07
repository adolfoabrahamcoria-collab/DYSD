#!/usr/bin/env python3
"""SYSD COM-002 R2: diez departamentos ejecutables por separado, sin APIs pagadas.
Cada area procesa la misma orden institucional, conserva su propio artefacto y
NO contacta clientes, publica ni aprueba gastos. No es IA autonoma.
"""
import argparse
import hashlib
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ORDEN = RAIZ / "operaciones" / "mision_independiente_002.json"
AREAS = {
    "direccion": "Dirección General",
    "android": "Reparación Android",
    "moviles": "Celulares y tablets",
    "iphone": "Diagnóstico iPhone",
    "diseno": "Diseño gráfico",
    "resumen": "Resumen Sol Ligero",
    "datos": "Elaboración de datos",
    "fechas": "Fechas de creación",
    "puntos": "Puntos clave",
    "charla": "Sol Ligero Charla",
}

def direccion(m):
    return {
        "prioridades": [
            "Revisar un mensaje comercial institucional antes de cualquier envío",
            "Confirmar canal público de contacto de al menos un posible cliente",
            "Solicitar validación del emblema oficial antes de imprimir la lona",
        ],
        "decisiones_reservadas": ["publicación", "contacto", "precio", "gasto", "fusionar main"],
        "aprobado": False,
    }

def android(m):
    return {
        "caso": m["equipo_simulado_android"],
        "protocolo": [
            "Inspección visual de puerto, cable y cargador SIN hacer suposiciones de causa",
            "No usar cargadores improvisados ni intervenir batería hinchada o dañada",
            "Registrar pruebas solo cuando se examine físicamente un equipo real",
        ],
        "diagnostico_real": "NO REALIZADO",
    }

def moviles(m):
    return {
        "entregable": "Formato de recepción para celular o tableta",
        "campos_para_uso_PRIVADO": ["folio", "tipo/modelo", "síntoma", "estado físico", "accesorios", "autorización de pruebas"],
        "instruccion": "Conservar datos de clientes fuera del repositorio público; no hacer restauraciones sin autorización",
        "recepciones_efectuadas": 0,
    }

def iphone(m):
    return {
        "caso": m["equipo_simulado_iphone"],
        "triage": [
            "Si hay humedad, no energizar ni conectar cargador",
            "Documentar estado exterior antes de intervenir, protegiendo componentes emparejados",
            "No prometer reparación, precio ni recuperación de datos sin diagnóstico físico",
        ],
        "diagnostico_real": "NO REALIZADO",
    }

def diseno(m):
    return {
        "pieza": "Guion para post institucional de 1080 x 1350 px, NO imagen final",
        "encabezado": m["empresa"],
        "subtitulo": m["lema"],
        "servicios": m["servicios"],
        "ubicacion": m["ubicacion"],
        "whatsapp": m["whatsapp_institucional"],
        "colores": ["crema", "café", "dorado"],
        "condicion": "Usar el emblema real solo después de obtenerlo; no usar energía solar ni publicar sin autorización",
    }

def resumen(m):
    texto = (
        "SYSD – Soporte e IA Sol Ligero ofrece soporte técnico, reparación "
        "de computadoras, informática, telefonía móvil, inteligencia "
        "artificial y diseño gráfico en Puruándiro, Michoacán. "
        "Tu equipo en buenas manos. Solicita información por el WhatsApp "
        + m["whatsapp_institucional"] + "."
    )
    assert len(texto.split()) <= 80
    return {"presentacion_comercial_borrador": texto, "palabras": len(texto.split()), "publicado": False}

def datos(m):
    return {
        "fuente": "COM-001 y prospectos.json; dos negocios verificados en sus webs oficiales el 2026-12-06",
        "prospectos_en_fuente": m["prospectos_identificados_previamente"],
        "prospectos_con_fuente_primaria": m["prospectos_validados"],
        "tarea": "Validar un medio público de contacto y vigencia antes de proponer un acercamiento",
        "dato_requerido": "URL verificable y fecha de consulta, sin registrar teléfonos privados ni inventar interés",
        "nuevos_contactos_validados": 0,
    }

def fechas(m):
    return {
        "fecha_de_orden": m["fecha"],
        "hitos": [
            {"fase": "Revisión interna", "condicion": "Revisar materiales cuando Dirección General los reciba"},
            {"fase": "Validación", "condicion": "Anotar fecha real al confirmar un contacto público"},
            {"fase": "Seguimiento", "condicion": "Proponer fecha solo después de un contacto autorizado"},
        ],
        "citas_externas_confirmadas": 0,
    }

def puntos(m):
    indicadores = {
        "identificados_en_fuente": m["prospectos_identificados_previamente"],
        "con_fuente_primaria": m["prospectos_validados"],
        "contactados": m["contactados"],
        "interesados": m["interesados"],
        "cotizados": m["cotizados"],
        "contratados": m["contratados"],
        "ingresos_atribuidos_mxn": m["ingresos_atribuidos_mxn"],
    }
    assert all(isinstance(x, int) and x >= 0 for x in indicadores.values())
    return {
        "tablero": indicadores,
        "interpretacion": "Ceros de COM-002 significan sin evidencia atribuible, NO que SYSD no tenga clientes",
        "ventas_demostradas_por_esta_mision": False,
    }

def charla(m):
    return {
        "borrador_sin_enviar": (
            "Buen día. Somos SYSD – Soporte e IA Sol Ligero, en Puruándiro. "
            "Brindamos soporte técnico, telefonía móvil, informática y diseño gráfico. "
            "¿Le interesaría recibir información de nuestros servicios? "
            "WhatsApp institucional: " + m["whatsapp_institucional"] + "."
        ),
        "condiciones": [
            "Dirección General debe autorizar el acercamiento",
            "Validar canal público y no enviar mensajes repetitivos",
            "No afirmar que el negocio solicitó asistencia",
        ],
        "mensajes_enviados": 0,
    }

EJECUTORES = {
    "direccion": direccion, "android": android, "moviles": moviles,
    "iphone": iphone, "diseno": diseno, "resumen": resumen,
    "datos": datos, "fechas": fechas, "puntos": puntos, "charla": charla,
}

def operar(area, salida):
    if area not in AREAS:
        raise ValueError("Departamento desconocido")
    orden = json.loads(ORDEN.read_text(encoding="utf-8"))
    # Admitir únicamente revisiones conocidas con su fecha correspondiente.
    # Evita que el cambio secuencial de folio y código rompa los diez jobs.
    revisiones = {"SYSD-COM-002-20261205": "2026-12-05",
                  "SYSD-COM-002-R2-20261206": "2026-12-06"}
    if orden.get("folio") not in revisiones or orden.get("fecha") != revisiones[orden["folio"]]:
        raise ValueError("Folio o fecha de COM-002 no reconocidos; revisar orden y versión")
    if len(orden.get("servicios", [])) != 6:
        raise ValueError("La orden debe contener seis servicios")
    if orden.get("autorizacion") != "PENDIENTE_DIRECCION_GENERAL":
        raise ValueError("Estado de autorización no permitido para el piloto")
    trabajo = EJECUTORES[area](orden)
    salida.mkdir(parents=True, exist_ok=True)
    bruto = json.dumps(trabajo, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
    (salida / "entregable.json").write_bytes(bruto)
    registro = {
        "folio": orden["folio"],
        "departamento": area,
        "nombre": AREAS[area],
        "tarea_realizada": "Procesamiento de una orden institucional por reglas Python",
        "evidencia": "entregable.json",
        "sha256": hashlib.sha256(bruto).hexdigest(),
        "estado": "BORRADOR_GENERADO_PARA_REVISION",
        "revision_humana": "PENDIENTE",
        "publicado": False,
        "contacto_externo": False,
        "motor": "Python; NO agente IA independiente",
    }
    (salida / "estado.json").write_text(
        json.dumps(registro, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    prueba = json.loads((salida / "entregable.json").read_text(encoding="utf-8"))
    estado = json.loads((salida / "estado.json").read_text(encoding="utf-8"))
    assert prueba == trabajo
    assert hashlib.sha256((salida / "entregable.json").read_bytes()).hexdigest() == estado["sha256"]
    assert estado["departamento"] == area and estado["revision_humana"] == "PENDIENTE"
    print(json.dumps({"departamento": area, "estado": estado["estado"], "sha256": estado["sha256"]}))
    return 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--area", required=True, choices=tuple(AREAS))
    ap.add_argument("--salida", type=Path, required=True)
    args = ap.parse_args()
    return operar(args.area, args.salida)

if __name__ == "__main__":
    raise SystemExit(main())
