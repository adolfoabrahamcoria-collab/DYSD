import os,json,urllib.request
from pathlib import Path
key=os.environ["GEMINI_API_KEY"]
prompt="""SYSD Soporte e IA Sol Ligero. Caso ficticio: cliente reporta Android no carga y luego informa exposición a líquido. Dirección General selecciona especialidades necesarias. Genera diagnóstico preliminar, orden de servicio, mensaje al cliente y seguimiento. No inventes mediciones, no energizar antes de revisión segura, no enviar mensajes ni gastar. Devuelve JSON con departamentos (lista de identificadores DEP-00 a DEP-09), diagnostico, orden, mensaje, seguimiento (textos). DEP-00 dirección, 01 Android, 02 recepción, 03 iPhone, 04 diseño, 05 resumen, 06 datos, 07 fechas, 08 seguimiento, 09 charla. No afirmes ejecución independiente."""
req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent",data=json.dumps({"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json","maxOutputTokens":2048}}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":key})
with urllib.request.urlopen(req,timeout=90) as r: data=json.load(r)
out=json.loads("".join(p["text"] for p in data["candidates"][0]["content"]["parts"] if "text" in p and not p.get("thought")))
assert {"DEP-00","DEP-01","DEP-02","DEP-08"}.issubset(set(out["departamentos"]))
assert "DEP-03" not in out["departamentos"]
assert all(isinstance(out[k],str) and out[k].strip() for k in ("diagnostico","orden","mensaje","seguimiento"))
out["estado"]="PENDIENTE_REVISION"
Path(__file__).with_name("caso_coordinado.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=False,indent=2))
