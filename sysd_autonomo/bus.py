import json
from pathlib import Path
import hashlib

BASE = Path(__file__).resolve().parent
def generar(resultados):
    tareas = {}
    for r in resultados:
        if r.get("estado") != "BORRADOR_GENERADO":
            continue
        clave = hashlib.sha256(("revision:"+r["id"]+":"+r["departamento"]).encode()).hexdigest()[:20]
        tareas[clave] = {"id":clave,"departamento":r["departamento"],"origen":"reglas_sysd","tarea_origen":r["id"],"titulo":"Revisar borrador generado y validar evidencia","estado":"PENDIENTE_REVISION","aprobada":False}
    return list(tareas.values())

if __name__ == "__main__":
    resultados=json.loads((BASE/"resultados_departamentos.json").read_text(encoding="utf-8"))
    propuestas=generar(resultados)
    assert propuestas==generar(resultados+resultados)
    assert all(not p["aprobada"] for p in propuestas)
    salida={"intercambio":{"folio":"GEM-002","origen":"Gemini","transporte":"manual","destino":"Sol Ligero"},"propuestas":propuestas}
    (BASE/"bus_resultados.json").write_text(json.dumps(salida,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(salida,ensure_ascii=False,indent=2))
