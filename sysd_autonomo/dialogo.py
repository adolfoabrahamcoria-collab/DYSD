import os,json,urllib.request
from pathlib import Path
p=Path(__file__).resolve().parent
m=json.loads((p/"mensaje_sol.json").read_text(encoding="utf-8"))
req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent",data=json.dumps({"contents":[{"parts":[{"text":m["consulta"]}]}],"generationConfig":{"maxOutputTokens":800}}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]})
with urllib.request.urlopen(req,timeout=60) as r: d=json.load(r)
respuesta="\n".join(x["text"] for x in d["candidates"][0]["content"]["parts"] if "text" in x and not x.get("thought"))
assert respuesta.strip()
print(json.dumps({"folio":m["folio"],"origen":"Gemini API","respuesta":respuesta},ensure_ascii=False))
