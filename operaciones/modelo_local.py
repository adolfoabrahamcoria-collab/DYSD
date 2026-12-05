"""Auditoría IA real con modelo GGUF local, sin API externa ni facturación."""
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "salida_modelo"
OUT.mkdir(exist_ok=True)
MODEL = os.getenv("MODEL_FILE", "/tmp/qwen.gguf")
BIN = os.getenv("LLAMA_CLI", "/tmp/llama.cpp/build/bin/llama-cli")

# Cada departamento recibe código verdadero, no plantillas ni casos inventados.
TASKS = [
    ("direccion", "Dirección General", "nube_unificada.py"),
    ("android", "Reparación Android", "funciones.py"),
    ("moviles", "Celulares y tablets", "ejecutar_cola.py"),
    ("iphone", "Diagnóstico iPhone", "caso_coordinado.py"),
    ("diseno", "Diseño gráfico", "diseno_nube.py"),
    ("resumen", "Resumen Sol Ligero", "bus.py"),
    ("datos", "Elaboración de datos", "departamentos_ia.py"),
    ("fechas", "Fechas de creación", "procesador.py"),
    ("puntos", "Resumir puntos clave", "nube_unificada.py"),
    ("charla", "Sol Ligero Charla", "dialogo.py"),
]

SOLO = os.getenv("SOLO")
if SOLO:
    TASKS = [t for t in TASKS if t[0] == SOLO]
    if not TASKS:
        raise SystemExit("Departamento SOLO no existe")
MARCAS = ["Loading model", "available commands", "[Start thinking]",
          "<think>", "Exiting...", "▄▄", "FIN DE CODIGO"]

results = []
for ident, department, filename in TASKS:
    src = BASE / "sysd_autonomo" / filename
    if not src.is_file():
        results.append({"departamento": ident, "estado": "ERROR", "detalle": f"Falta {filename}"})
        continue
    code = src.read_text(encoding="utf-8")[:2900]
    prompt = (
        "/no_think\n"
        f"Audita este código REAL del departamento {department} de SYSD. "
        "No inventes ejecución ni fallos. Menciona UNA observación comprobable sobre una línea o función "
        "visible y una acción de prueba concreta. Si no hay información suficiente, dilo. "
        "Responde en español, 45 a 75 palabras, sin razonamientos internos y sin volver a copiar el código.\n"
        f"Archivo: sysd_autonomo/{filename}\nCODIGO:\n{code}\nFIN DE CODIGO"
    )
    command = [
        BIN, "-m", MODEL, "-p", prompt, "-n", "220", "-c", "3072", "-t", "4",
        "--single-turn", "--simple-io", "--no-display-prompt", "--no-show-timings",
        "--reasoning", "off", "--temp", "0.3",
    ]
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=100,
                              check=False, stdin=subprocess.DEVNULL)
        if SOLO:
            (OUT / "diagnostico.json").write_text(json.dumps({
                "departamento": ident,
                "returncode": done.returncode,
                "len_stdout": len(done.stdout),
                "len_stderr": len(done.stderr),
                "marcas_en_stdout": [m for m in MARCAS if m in done.stdout],
                "stdout_inicio": repr(done.stdout[:700]),
                "stdout_final": repr(done.stdout[-700:]),
                "stderr_final": repr(done.stderr[-1500:]),
            }, ensure_ascii=False, indent=2), encoding="utf-8")
        raw = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", done.stdout)
        # llama-cli en modo interactivo imprime el banner, el prompt y Exiting.
        # Delimitar la respuesta ANTES de aplicar los controles de calidad.
        if "\n> " not in raw:
            text = ""
        else:
            echoed = raw.split("\n> ", 1)[-1]
            if " ... (truncated)\n" in echoed:
                text = echoed.rsplit(" ... (truncated)\n", 1)[-1]
            elif prompt in echoed:
                text = echoed.rsplit(prompt, 1)[-1]
            elif "FIN DE CODIGO" in echoed:
                text = echoed.rsplit("FIN DE CODIGO", 1)[-1]
            else:
                text = ""
            text = re.split(r"\n\s*Exiting\.\.\.", text, maxsplit=1)[0].strip()
        if SOLO:
            diag_path = OUT / "diagnostico.json"
            diag = json.loads(diag_path.read_text(encoding="utf-8"))
            diag["respuesta_extraida"] = text[:700]
            diag["len_extraido"] = len(text)
            diag_path.write_text(json.dumps(diag, ensure_ascii=False, indent=2), encoding="utf-8")
        invalid = (
            done.returncode != 0 or len(text) < 70
            or any(marker in text for marker in [
                "Loading model", "available commands", "[Start thinking]", "<think>",
                "Exiting...", "▄▄", "FIN DE CODIGO",
            ])
        )
        if invalid:
            results.append({
                "departamento": ident, "archivo": filename, "estado": "ERROR_FORMATO",
                "detalle": "La salida del motor no supera el control de calidad.",
            })
        else:
            results.append({
                "departamento": ident, "archivo": filename,
                "estado": "PENDIENTE_REVISION", "respuesta": text[:1300],
            })
    except (OSError, subprocess.TimeoutExpired) as exc:
        results.append({"departamento": ident, "archivo": filename, "estado": "ERROR",
                        "detalle": str(exc)[:180]})

valid = sum(r["estado"] == "PENDIENTE_REVISION" for r in results)
report = {
    "fecha_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "modelo": "Qwen3-0.6B-Q8_0 local",
    "fuente": "Archivos de código reales, por departamento",
    "validos": valid, "total": len(results), "resultados": results,
    "nota": "Las propuestas de IA requieren validación humana. No modifica código ni publica.",
}
(OUT / "informe.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Respuestas que pasaron control de calidad: {valid}/{len(results)}")
if valid != len(results):
    sys.exit(1)
