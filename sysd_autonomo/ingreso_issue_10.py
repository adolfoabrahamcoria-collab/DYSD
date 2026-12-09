"""Piloto de ingreso CONTROLADO para issue #10; sin red, secretos ni IA externa.

No modifica main, no lee automáticamente issues y no publica resultados.
Las 10 fichas son borradores de prueba, NO diagnósticos de hardware.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

FOLIO = "SYSD-AUTO-20261209"
ISSUE_URL = "https://github.com/adolfoabrahamcoria-collab/DYSD/issues/10"
CLAVES = {"folio", "issue", "origen", "tipo_caso",
          "aprobado_para_simulacion", "marca", "modelo", "sintoma", "pruebas_realizadas"}


def canonico(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def validar_entrada(d):
    if not isinstance(d, dict) or set(d) != CLAVES:
        raise ValueError("esquema no autorizado: claves faltantes o adicionales")
    esperado = {
        "folio": FOLIO, "issue": 10, "origen": ISSUE_URL,
        "tipo_caso": "ficticio", "aprobado_para_simulacion": True,
        "marca": "Samsung", "modelo": "DESCONOCIDO",
        "sintoma": "No carga", "pruebas_realizadas": [],
    }
    if d != esperado:
        raise ValueError("caso diferente del issue #10 aprobado; no procesar")
    return d


def entregables(d):
    base = f"{d['marca']} ficticio — {d['sintoma'].lower()} — modelo {d['modelo']}"
    return {
        "DEP-00": {"tipo": "plan_direccion", "caso": base,
                   "areas": [f"DEP-{i:02d}" for i in range(10)],
                   "autorizaciones": "Solo simulación interna; no publicar, facturar ni intervenir equipos"},
        "DEP-01": {"tipo": "diagnostico_android_condicionado",
                   "REPORTADO": "Samsung ficticio no carga",
                   "OBSERVADO_TALLER": "Ninguno; no hay equipo físico ni mediciones",
                   "POSIBLE": ["Cable o adaptador", "Puerto de carga", "Batería o circuito de carga"],
                   "DESCONOCIDO": ["Modelo", "Tipo de conector", "Historial", "Voltajes", "Consumo"],
                   "PLAN": ["Identificar el modelo; comprobar estado físico y posible hinchazón",
                            "Si es seguro, inspeccionar puerto sin energizar un equipo con indicios de daño",
                            "Con condiciones seguras, comprobar accesorios compatibles y medir externamente",
                            "Solicitar autorización específica antes de abrir o reparar"],
                   "DIAGNOSTICO_CONFIRMADO": False},
        "DEP-02": {"tipo": "recepcion_ficticia", "folio": "REC-SIM-20261209-010",
                   "marca": d["marca"], "modelo": d["modelo"],
                   "falla_reportada": d["sintoma"], "pruebas_taller": [],
                   "cotizacion_reparacion": "POR COTIZAR tras inspección real",
                   "precio_reparacion_mxn": None},
        "DEP-03": {"tipo": "alcance_iphone", "aplicabilidad": "NO APLICA",
                   "motivo": "El caso reporta Samsung, no iPhone; evitar diagnóstico Apple ficticio"},
        "DEP-04": {"tipo": "brief_grafico_interno", "pieza": "Ficha visual del caso ficticio",
                   "paleta": ["crema", "café", "dorado"],
                   "emblema": "PENDIENTE de recurso original verificable",
                   "contacto": "No usar en simulación",
                   "arte_final": False, "publicacion_impresion": "BLOQUEADA"},
        "DEP-05": {"tipo": "resumen_ejecutivo",
                   "resumen": "Recepción y diagnóstico documental de Samsung ficticio sin carga.",
                   "hecho": "Se crearon borradores basados en la entrada autorizada.",
                   "no_verificado": "Equipo, pruebas físicas, diagnóstico final, reparación y costos"},
        "DEP-06": {"tipo": "datos_y_fuentes", "fuente": d["origen"],
                   "datos_confirmados_para_simulacion": {
                       "marca": d["marca"], "modelo": d["modelo"], "sintoma": d["sintoma"]},
                   "cliente": None, "mediciones": None, "precio": None},
        "DEP-07": {"tipo": "cronologia", "fecha_fundacion_sysd": "2026-09-01",
                   "folio_caso": d["folio"], "fecha_orden": "2026-12-09",
                   "fecha_ultima_modificacion": "NO VERIFICADO EN EL EXPEDIENTE",
                   "nota": "Fecha de fundación distinta de fechas de creación del expediente"},
        "DEP-08": {"tipo": "puntos_criticos",
                   "acuerdos": ["No inventar datos del equipo",
                               "No abrir ni energizar equipos inseguros",
                               "No autorizar costos ni contacto con clientes"],
                   "pendientes": ["Modelo exacto", "Inspección física", "Diagnóstico", "Cotización"],
                   "siguiente_accion": "Revisión humana del borrador simulado"},
        "DEP-09": {"tipo": "borrador_atencion_NO_ENVIADO",
                   "mensaje": "Gracias por informar que su Samsung no carga. "
                              "El modelo y la causa están pendientes de revisión física. "
                              "Antes de intervenir, presentaremos diagnóstico y presupuesto.",
                   "enviado": False},
    }


def ejecutar(entrada, salida):
    # Acepta un diccionario ya validado desde el issue o un JSON local de pruebas.
    if isinstance(entrada, dict):
        d = validar_entrada(entrada)
    else:
        d = validar_entrada(json.loads(Path(entrada).read_text(encoding="utf-8")))
    digest = sha256(canonico(d))
    fichas = entregables(d)
    if set(fichas) != {f"DEP-{i:02d}" for i in range(10)}:
        raise ValueError("falta departamento")
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    manifiesto = salida / "estado_issue_10.json"
    if manifiesto.exists():
        anterior = json.loads(manifiesto.read_text(encoding="utf-8"))
        if anterior.get("sha256_entrada") != digest:
            raise ValueError("folio ya usado con contenido diferente")
        archivos = anterior.get("departamentos", {})
        if all((salida / nombre).exists() and
               sha256((salida / nombre).read_text(encoding="utf-8")) == dato["sha256"]
               for nombre, dato in archivos.items()) and len(archivos) == 10:
            return {"estado": "SIN_CAMBIOS", "folio": FOLIO, "sha256_entrada": digest}
        raise ValueError("salida previa inconsistente; revisión necesaria")
    archivos = {}
    for dep, ficha in sorted(fichas.items()):
        data = {"folio": FOLIO, "departamento": dep, "origen": ISSUE_URL,
                "estado": "BORRADOR_PENDIENTE_REVISION", "calidad": "REGLAS",
                "aprobacion_humana": "PENDIENTE", "evidencia": ficha,
                "errores": [], "siguiente_accion": "Revisión humana independiente"}
        texto = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        nombre = f"{dep}.json"
        (salida / nombre).write_text(texto, encoding="utf-8")
        archivos[nombre] = {"sha256": sha256(texto), "estado": "BORRADOR_PENDIENTE_REVISION"}
    informe = {"folio": FOLIO, "issue": ISSUE_URL, "tipo": "ficticio",
               "sha256_entrada": digest, "total": len(archivos),
               "departamentos": archivos, "evaluacion": "REGLAS_SIN_APROBACION_HUMANA",
               "motor": "Python determinista sin API externa",
               "run_id": os.environ.get("GITHUB_RUN_ID", "PRUEBA_LOCAL"),
               "commit": os.environ.get("GITHUB_SHA", "NO_VERIFICADO"),
               "rama": os.environ.get("GITHUB_REF_NAME", "NO_VERIFICADA"),
               "no_acredita": ["lectura automatica del issue", "schedule real",
                                "calidad integral", "autonomia de Gemini",
                                "deduplicacion entre runners efimeros"]}
    manifiesto.write_text(json.dumps(informe, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    return informe


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--entrada", type=Path,
                        default=Path(__file__).parent / "entradas_aprobadas" / "issue_10.json")
    parser.add_argument("--salida", type=Path,
                        default=Path(__file__).parent / "salida_issue10")
    args = parser.parse_args()
    resultado = ejecutar(args.entrada, args.salida)
    print(json.dumps({"folio": resultado["folio"], "estado": resultado.get("estado", "BORRADOR_GENERADO"),
                      "total": resultado.get("total", 10)}, ensure_ascii=False))
