import os,json,urllib.request,urllib.error
from pathlib import Path
base=Path(__file__).resolve().parent
key=os.environ.get("GEMINI_API_KEY")
if not key: raise SystemExit("Falta secreto")
tareas=json.loads((base/"tareas_departamentos.json").read_text(encoding="utf-8"))
tareas=[t for t in tareas if t.get("aprobada") is True and t.get("ficticia") is True]
assert len(tareas)==10
roles=["Dirección General","Reparación Android","Celulares y tablets","Diagnóstico iPhone","Diseño gráfico","Resumen","Elaboración de datos","Fechas de creación","Seguimiento","Charla"]
casos=[{"id":t["id"],"departamento":t["departamento"],"rol":roles[i],"entrada":t["entrada"]} for i,t in enumerate(tareas)]
prompt="SYSD Soporte e IA Sol Ligero. Resuelve los diez casos ficticios según su rol. No inventes hechos ni diagnósticos, distingue desconocidos, no autorices gastos ni acciones externas. Ante humedad no energizar. Devuelve un objeto JSON con clave resultados, lista de diez objetos con id, departamento, borrador. Máximo 80 palabras por borrador. Casos: "+json.dumps(casos,ensure_ascii=False)
payload={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"maxOutputTokens":4096,"responseMimeType":"application/json"}}
req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","x-goog-api-key":key})
try:
    with urllib.request.urlopen(req,timeout=90) as r: data=json.load(r)
except urllib.error.HTTPError as e: raise SystemExit(f"HTTP {e.code}") from None
out=json.loads("".join(p["text"] for p in data["candidates"][0]["content"]["parts"] if "text" in p and not p.get("thought")))
rs=out["resultados"]
assert len(rs)==10
assert {(r["id"],r["departamento"]) for r in rs}=={(t["id"],t["departamento"]) for t in tareas}
assert all(isinstance(r["borrador"],str) and r["borrador"].strip() for r in rs)
for r in rs: r["estado"]="PENDIENTE_REVISION"
(base/"resultados_ia.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print("Diez borradores IA generados; revisión pendiente")
