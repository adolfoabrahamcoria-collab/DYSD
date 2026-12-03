import json
from pathlib import Path
from funciones import ejecutar

base = Path(__file__).resolve().parent
cola = json.loads((base / "tareas_departamentos.json").read_text(encoding="utf-8"))
resultados = []
vistos = set()
for tarea in cola:
    folio = tarea["id"]
    if folio in vistos:
        raise ValueError("Folio duplicado")
    vistos.add(folio)
    registro = {"id": folio, "departamento": tarea["departamento"]}
    if tarea.get("aprobada") is not True or tarea.get("ficticia") is not True:
        registro["estado"] = "PENDIENTE_REVISION"
    else:
        try:
            registro["resultado"] = ejecutar(tarea["departamento"], tarea["entrada"])
            registro["estado"] = "BORRADOR_GENERADO"
        except (ValueError, KeyError, TypeError) as e:
            registro.update(estado="ERROR", detalle=type(e).__name__)
    resultados.append(registro)
print(json.dumps(resultados, ensure_ascii=False, indent=2))
(base / "resultados_departamentos.json").write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")
assert not any(r["estado"] == "ERROR" for r in resultados)
