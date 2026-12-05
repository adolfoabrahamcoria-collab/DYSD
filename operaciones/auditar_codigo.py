"""Auditoría operativa sin API, sin paquetes externos y sin datos de clientes."""
import ast, json, pathlib, datetime, sys
base=pathlib.Path(__file__).resolve().parents[1]
files=sorted((base/"sysd_autonomo").glob("*.py"))
results=[]
for p in files:
    try:
        source=p.read_text(encoding="utf-8")
        tree=ast.parse(source,filename=str(p))
        imports=sorted({(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)} |
                       {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names})
        results.append({"archivo":str(p.relative_to(base)),"estado":"SINTAXIS_OK","lineas":len(source.splitlines()),"imports":imports})
    except (SyntaxError,UnicodeError,OSError) as e:
        results.append({"archivo":str(p.relative_to(base)),"estado":"ERROR","detalle":str(e)[:300]})
output={"fecha_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "tipo":"auditoria_codigo_real","archivos_revisados":len(results),
        "errores":sum(r["estado"]=="ERROR" for r in results),"resultados":results,
        "limites":"Análisis sintáctico; no ejecuta reparaciones ni confirma lógica funcional"}
out=base/"auditoria_salida"
out.mkdir(exist_ok=True)
(out/"informe.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Archivos: {len(results)}; errores sintácticos: {output['errores']}")
sys.exit(1 if output["errores"] else 0)
