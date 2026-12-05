"""Motor de análisis real con Qwen local; no utiliza APIs de pago."""
import json, os, pathlib, subprocess, datetime
base=pathlib.Path(__file__).resolve().parents[1]
out=base/"salida_modelo";out.mkdir(exist_ok=True)
roles=[
("direccion","Dirección General: prioriza fallas técnicas y decisiones pendientes"),
("android","Reparación Android: evalúa riesgos del flujo de diagnóstico"),
("moviles","Celulares y tablets: revisa recepción y trazabilidad"),
("iphone","Diagnóstico iPhone: identifica faltantes de seguridad"),
("diseno","Diseño gráfico: revisa validación de entregables"),
("resumen","Resumen Sol Ligero: sintetiza hallazgos técnicos"),
("datos","Elaboración de datos: revisa estructura de registros"),
("fechas","Fechas de creación: identifica errores de fechas y registros"),
("puntos","Resumir puntos clave: identifica pendientes comprobables"),
("charla","Sol Ligero Charla: redacta preguntas técnicas pendientes")
]
files=sorted((base/"sysd_autonomo").glob("*.py"))
if not files: raise SystemExit("No se encontró código real")
evidence="\n".join(f"{p.name}: {len(p.read_text(encoding='utf-8').splitlines())} líneas; funciones: "+", ".join(__import__("re").findall(r"^def ([a-zA-Z_][a-zA-Z_0-9]*)\\(",p.read_text(encoding="utf-8"),__import__("re").M)[:12]) for p in files)
if len(evidence)>6000: evidence=evidence[:6000]
model=os.environ.get("MODEL_FILE","/tmp/qwen.gguf")
binary=os.environ.get("LLAMA_CLI","/tmp/llama.cpp/build/bin/llama-cli")
records=[]
for ident,role in roles:
    prompt=("Eres auditor del departamento SYSD: "+role+". Evalúa solamente estos datos reales del repositorio. "
            "No inventes ejecución, clientes ni errores. Propón UNA mejora específica que pueda verificarse en el código, "
            "explica qué archivo inspeccionar y cómo comprobarla. Español mexicano, máximo 100 palabras. "
            "No publiques, no compres, no cambies archivos. Datos:\n"+evidence)
    try:
        p=subprocess.run([binary,"-m",model,"-p",prompt,"-n","180","-c","2048","-t","4","--no-display-prompt"],
                         text=True,capture_output=True,timeout=110,check=False)
        answer=p.stdout.strip()[-4000:]
        if p.returncode or not answer: raise RuntimeError("inferencia fallida")
        records.append({"departamento":ident,"estado":"PENDIENTE_REVISION","respuesta":answer})
    except Exception as exc:
        records.append({"departamento":ident,"estado":"ERROR","detalle":str(exc)[:200]})
report={"fecha_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"modelo":"Qwen3-0.6B-Q8_0 local","fuente":"Código real del repositorio","resultados":records}
(out/"informe.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("Departamentos completados:",sum(x["estado"]=="PENDIENTE_REVISION" for x in records))
if any(x["estado"]=="ERROR" for x in records): raise SystemExit(1)
