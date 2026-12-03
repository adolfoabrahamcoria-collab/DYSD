import os, json, urllib.request, urllib.error
key = os.environ.get("GEMINI_API_KEY")
if not key:
    raise SystemExit("Falta configurar GEMINI_API_KEY en GitHub Secrets")
model = "gemini-3.1-flash-lite"
url = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent"
payload = {"contents":[{"parts":[{"text":"SYSD: caso ficticio de un teléfono que no carga. Separa hechos, incógnitas y plan seguro. No inventes diagnóstico. Máximo 150 palabras."}]}],"generationConfig":{"maxOutputTokens":512}}
req = urllib.request.Request(url,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","x-goog-api-key":key})
try:
    with urllib.request.urlopen(req,timeout=60) as response:
        data=json.load(response)
except urllib.error.HTTPError as e:
    raise SystemExit(f"Gemini API respondió HTTP {e.code}") from None
parts=data["candidates"][0]["content"]["parts"]
result="\n".join(p["text"] for p in parts if "text" in p and not p.get("thought"))
if not result.strip():
    raise SystemExit("Respuesta vacía")
print(result)
