"""Genera borradores ficticios por IA con respaldo explícito por reglas.

Nunca confunde identificadores del modelo con tareas reales ni aprueba resultados.
"""
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

from funciones import ejecutar

BASE = Path(__file__).resolve().parent
ROLES = [
    "Dirección General", "Reparación Android", "Celulares y tablets",
    "Diagnóstico iPhone", "Diseño gráfico", "Resumen",
    "Elaboración de datos", "Fechas de creación", "Seguimiento", "Charla",
]
MODELO = "gemini-3.1-flash-lite"


def cargar_tareas():
    tareas = json.loads((BASE / "tareas_departamentos.json").read_text(encoding="utf-8"))
    tareas = [t for t in tareas if t.get("aprobada") is True and t.get("ficticia") is True]
    if len(tareas) != 10:
        raise ValueError("Se requieren exactamente diez tareas ficticias aprobadas")
    if {t.get("departamento") for t in tareas} != {f"DEP-{i:02d}" for i in range(10)}:
        raise ValueError("Los departamentos deben ser diez y únicos")
    if len({t.get("id") for t in tareas}) != 10:
        raise ValueError("Folios duplicados")
    if any(not isinstance(t.get("entrada"), dict) for t in tareas):
        raise ValueError("Entrada de tarea inválida")
    return tareas


def validar_respuestas(tareas, respuesta):
    """Solo admite diez pares folio/departamento exactos; no reasigna por posición."""
    if not isinstance(respuesta, dict) or not isinstance(respuesta.get("resultados"), list):
        raise ValueError("Respuesta sin lista de resultados")
    rs = respuesta["resultados"]
    if len(rs) != len(tareas):
        raise ValueError("Cantidad de resultados distinta")
    esperados = {(t["id"], t["departamento"]) for t in tareas}
    por_par = {}
    for item in rs:
        if not isinstance(item, dict):
            raise ValueError("Resultado inválido")
        par = (item.get("id"), item.get("departamento"))
        borrador = item.get("borrador")
        if par not in esperados or par in por_par:
            raise ValueError("Identificadores erróneos o duplicados")
        if not isinstance(borrador, str) or not borrador.strip():
            raise ValueError("Borrador vacío")
        if re.search(r"\b(?:se (?:procede|procederá|iniciará)|procediendo|se ha recibido|se ha registrado|a su disposición)\b", borrador, re.I):
            raise ValueError("Acuse o promesa, no entregable")
        if len(borrador.split()) > (30 if par[1] == "DEP-05" else 80):
            raise ValueError("Borrador excede 80 palabras")
        por_par[par] = borrador.strip()
    return [
        {"id": t["id"], "departamento": t["departamento"],
         "borrador": por_par[(t["id"], t["departamento"])],
         "estado": "PENDIENTE_REVISION", "motor": "Gemini; calidad no aprobada"}
        for t in tareas
    ]


def respaldo_reglas(tareas):
    """Entrega interna verificable; NO es salida de un modelo de IA."""
    return [
        {"id": t["id"], "departamento": t["departamento"],
         "borrador": json.dumps(ejecutar(t["departamento"], t["entrada"]), ensure_ascii=False),
         "estado": "BORRADOR_REGLAS_PENDIENTE_REVISION",
         "motor": "reglas Python, sin IA"}
        for t in tareas
    ]


def solicitar_ia(tareas, key):
    casos = [
        {"id": t["id"], "departamento": t["departamento"],
         "rol": ROLES[int(t["departamento"][-2:])], "entrada": t["entrada"]}
        for t in tareas
    ]
    prompt = (
        "SYSD Soporte e IA Sol Ligero. Resuelve los diez casos ficticios. "
        "Repite literalmente cada id y departamento en su resultado; no los cambies "
        "ni combines los casos. No inventes hechos, diagnósticos ni mediciones. "
        "No autorices gastos ni acciones externas. Si hubo humedad, no energizar. "
        "Devuelve JSON con clave resultados: diez objetos con id, departamento y borrador. "
        "Entrega el resultado concreto ahora, no acuses de recibo, promesas ni estados de avance. "
        "DEP-00: asignaciones concretas; DEP-01 y DEP-03: pasos seguros sin energizar; "
        "DEP-02: ficha con campos desconocidos; DEP-04: especificación y texto de lona, no afirmar imagen creada; "
        "DEP-05: resumen real máximo 30 palabras; DEP-06: campos y valores; DEP-07: fecha; "
        "DEP-08: reportado y siguiente acción; DEP-09: respuesta útil. "
        "Datos institucionales autorizados: SYSD – Soporte e IA Sol Ligero, Puruándiro, Michoacán, "
        "fundación 1 de septiembre de 2026, lema Tu equipo en buenas manos. "
        "Máximo 80 palabras por borrador. Casos: "
        + json.dumps(casos, ensure_ascii=False)
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "maxOutputTokens": 4096, "temperature": 0.1,
            "responseMimeType": "application/json",
            "responseSchema": {
                "type": "OBJECT",
                "properties": {"resultados": {"type": "ARRAY", "items": {
                    "type": "OBJECT",
                    "properties": {
                        "id": {"type": "STRING"},
                        "departamento": {"type": "STRING"},
                        "borrador": {"type": "STRING"},
                    },
                    "required": ["id", "departamento", "borrador"],
                }}},
                "required": ["resultados"],
            },
        },
    }
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/"
        + MODELO + ":generateContent",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    with urllib.request.urlopen(req, timeout=90) as response:
        data = json.load(response)
    partes = data["candidates"][0]["content"]["parts"]
    texto = "".join(p["text"] for p in partes if "text" in p and not p.get("thought"))
    return json.loads(texto)


def main():
    tareas = cargar_tareas()
    key = os.environ.get("GEMINI_API_KEY")
    fuente = "reglas_python_respaldo"
    motivo = "sin_clave_ia"
    resultados = None
    if key:
        try:
            resultados = validar_respuestas(tareas, solicitar_ia(tareas, key))
            fuente = "gemini"
            motivo = "respuesta_estructuralmente_valida"
        except urllib.error.HTTPError as exc:
            motivo = f"gemini_http_{exc.code}"
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError,
                IndexError, TypeError, OSError, json.JSONDecodeError) as exc:
            motivo = f"gemini_no_validado_{type(exc).__name__}"
    if resultados is None:
        resultados = respaldo_reglas(tareas)
    informe = {
        "resultados": resultados,
        "total": len(resultados),
        "fuente": fuente,
        "motivo": motivo,
        "calidad_semantica_aprobada": False,
        "revision_humana": "PENDIENTE",
        "nota": "Los resultados de reglas NO son inteligencia artificial.",
    }
    (BASE / "resultados_ia.json").write_text(
        json.dumps(informe, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "total": len(resultados), "fuente": fuente, "motivo": motivo,
        "revision_humana": "PENDIENTE"
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
