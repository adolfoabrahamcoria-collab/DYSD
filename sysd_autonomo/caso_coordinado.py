"""Caso ficticio SYSD: Dirección asigna roles, Gemini redacta."""
import json
import os
import urllib.request
from pathlib import Path

DEPARTAMENTOS = ["DEP-00", "DEP-01", "DEP-02", "DEP-08"]
CAMPOS = ("diagnostico", "orden", "mensaje", "seguimiento")
PROMPT = """SYSD Soporte e IA Sol Ligero. Caso ficticio: Android no carga;
se informa exposición a líquido. Dirección asignó DEP-00, DEP-01, DEP-02 y DEP-08.
Devuelve un objeto JSON con cuatro textos no vacíos: diagnostico, orden, mensaje,
seguimiento. No inventes mediciones. No energizar ni cargar antes de revisión
segura. No enviar mensajes ni gastar. Borrador para revisión humana."""

def validar(respuesta):
    if not isinstance(respuesta, dict):
        raise ValueError("Se requiere un objeto JSON")
    if any(not isinstance(respuesta.get(c), str) or not respuesta[c].strip() for c in CAMPOS):
        raise ValueError("Faltan textos obligatorios")
    return {"departamentos": list(DEPARTAMENTOS),
            **{c: respuesta[c].strip() for c in CAMPOS},
            "estado": "PENDIENTE_REVISION"}

def main():
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("Falta secreto GEMINI_API_KEY")
    payload = {"contents": [{"parts": [{"text": PROMPT}]}],
               "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 2048,
                  "responseSchema": {"type": "OBJECT", "properties": {c: {"type": "STRING"} for c in CAMPOS}, "required": list(CAMPOS)}}}
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            data = json.load(r)
        parts = data["candidates"][0]["content"]["parts"]
        out = validar(json.loads("".join(p["text"] for p in parts if "text" in p and not p.get("thought"))))
    except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
        raise SystemExit(f"Caso coordinado no validado: {type(exc).__name__}") from None
    Path(__file__).with_name("caso_coordinado.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
