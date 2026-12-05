#!/usr/bin/env python3
"""Piloto Qwen de SYSD: audita código real sin editarlo y exige revisión humana."""
import argparse
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parents[1]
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
MARCAS_PROHIBIDAS = (
    "Loading model", "available commands", "[Start thinking]", "<think>",
    "</think>", "▄▄", "FIN DE CODIGO", "[ Prompt:",
)
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
SALIDA_FINAL = re.compile(r"\n\s*Exiting\.\.\.[\s\S]*$", re.IGNORECASE)
TRUNCADO_ECO = " ... (truncated)\n"
TIEMPOS = re.compile(r"^[ \t]*\[ Prompt:.*\][ \t]*$", re.MULTILINE)
LIMITE_CODIGO = 2900


def preparar_codigo(path: Path, limite: int = LIMITE_CODIGO) -> tuple[str, bool]:
    src = path.read_text(encoding="utf-8")
    if len(src) <= limite:
        return src, False
    corte = src.rfind("\n", 0, limite)
    if corte < 200:
        corte = limite
    return src[:corte], True


def extraer_respuesta(stdout: str, prompt: str) -> tuple[str, str]:
    """Extrae respuestas sin aceptar eco/razonamiento; preserva citas Markdown."""
    raw = TIEMPOS.sub("", ANSI.sub("", stdout).replace("\r", ""))
    if prompt in raw:
        cuerpo = raw.rsplit(prompt, 1)[-1]
    elif TRUNCADO_ECO in raw and "\n> " in raw:
        cuerpo = raw.rsplit(TRUNCADO_ECO, 1)[-1]
    elif raw.lstrip().startswith(">"):
        return "", "eco_no_delimitable"
    elif "\n> " in raw:
        if any(m in raw for m in ("Loading model", "available commands", "▄▄")):
            return "", "eco_no_delimitable"
        cuerpo = raw  # No dividir una respuesta directa por una cita Markdown.
    else:
        cuerpo = raw
    cuerpo = SALIDA_FINAL.sub("", cuerpo).strip()
    cuerpo = re.sub(r"\n>\s*$", "", cuerpo).strip()
    if not cuerpo:
        return "", "salida_vacia"
    if "[Start thinking]" in cuerpo or "<think>" in cuerpo or "</think>" in cuerpo:
        return "", "razonamiento_interno"
    if any(m in cuerpo for m in MARCAS_PROHIBIDAS):
        return "", "texto_de_control_en_respuesta"
    if len(cuerpo) < 70:
        return "", "respuesta_demasiado_corta"
    if len(cuerpo) > 2000:
        return "", "respuesta_demasiado_larga"
    # El prompt pide 45-75 palabras; se tolera 20-110, no aprobación semántica.
    if not 20 <= len(cuerpo.split()) <= 110:
        return "", "palabras_fuera_de_rango"
    return cuerpo, "ok"


def primera_linea_stderr(stderr: str) -> str:
    """Diagnóstico acotado; enmascara tokens y correos comunes."""
    primera = next((x.strip() for x in stderr.splitlines() if x.strip()), "")[:200]
    primera = re.sub(r"(?i)(?:gh[pousr]_|github_pat_|sk-)[A-Za-z0-9_-]+", "[TOKEN]", primera)
    primera = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[CORREO]", primera)
    return primera


def construir_prompt(departamento: str, archivo: str, codigo: str, parcial: bool) -> str:
    advertencia = ("\n[CÓDIGO PARCIAL: hay más líneas no mostradas; no concluyas sobre el resto.]"
                   if parcial else "")
    return (
        "/no_think\n"
        f"Audita el código visible del departamento {departamento} de SYSD. "
        "Di una observación comprobable y una prueba concreta. No inventes fallos "
        "o pruebas ejecutadas. Si es parcial, indícalo. Español mexicano, 45 a 75 "
        "palabras y sin razonamiento interno.\n"
        f"Archivo: sysd_autonomo/{archivo}\nCODIGO:\n{codigo}"
        f"{advertencia}\nFIN DE CODIGO"
    )


def auditar(base: Path, destino: Path, motor: str, modelo: str,
            solo: str | None = None, max_tareas: int | None = None) -> dict:
    destino.mkdir(parents=True, exist_ok=True)
    tareas = [t for t in TASKS if t[0] == solo] if solo else TASKS
    if solo and not tareas:
        raise ValueError("Departamento SOLO no existe")
    if max_tareas is not None:
        if max_tareas < 1:
            raise ValueError("max_tareas debe ser positivo")
        tareas = tareas[:max_tareas]
    resultados = []
    for ident, departamento, archivo in tareas:
        src = base / "sysd_autonomo" / archivo
        item = {"departamento": ident, "archivo": archivo}
        if not src.is_file():
            resultados.append({**item, "estado": "ERROR", "motivo": "fuente_ausente"})
            continue
        try:
            codigo, parcial = preparar_codigo(src)
            prompt = construir_prompt(departamento, archivo, codigo, parcial)
            comando = [
                motor, "-m", modelo, "-p", prompt, "-n", "220", "-c", "3072",
                "-t", "4", "--single-turn", "--simple-io", "--no-display-prompt",
                "--no-show-timings", "--reasoning", "off", "--temp", "0.3",
            ]
            p = subprocess.run(comando, capture_output=True, text=True,
                               stdin=subprocess.DEVNULL, timeout=100, check=False)
            if p.returncode != 0:
                resultados.append({**item, "estado": "ERROR_EJECUCION",
                    "motivo": "llama_cli_error", "returncode": p.returncode,
                    "longitud_stdout": len(p.stdout), "longitud_stderr": len(p.stderr),
                    "stderr_primera_linea": primera_linea_stderr(p.stderr)})
                continue
            respuesta, motivo = extraer_respuesta(p.stdout, prompt)
            if motivo != "ok":
                resultados.append({**item, "estado": "ERROR_FORMATO", "motivo": motivo,
                                   "longitud_stdout": len(p.stdout),
                                   "codigo_parcial": parcial})
                continue
            resultados.append({**item, "estado": "PENDIENTE_REVISION",
                               "respuesta": respuesta, "codigo_parcial": parcial})
        except subprocess.TimeoutExpired:
            resultados.append({**item, "estado": "ERROR_EJECUCION", "motivo": "timeout"})
        except (OSError, UnicodeError) as exc:
            resultados.append({**item, "estado": "ERROR_EJECUCION",
                               "motivo": type(exc).__name__})
    validos = sum(x["estado"] == "PENDIENTE_REVISION" for x in resultados)
    informe = {
        "fecha_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "modelo": "Qwen GGUF local (piloto)", "validos": validos,
        "total": len(resultados), "resultados": resultados,
        "nota": "Revisión humana obligatoria; no publica ni modifica código auditado.",
    }
    (destino / "informe.json").write_text(
        json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return informe


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--base", type=Path, default=BASE)
    p.add_argument("--destino", type=Path)
    p.add_argument("--solo", default=os.getenv("SOLO"))
    p.add_argument("--max-tareas", type=int)
    args = p.parse_args()
    destino = args.destino or args.base / "salida_modelo"
    try:
        informe = auditar(
            args.base, destino,
            os.getenv("LLAMA_CLI", "/tmp/llama.cpp/build/bin/llama-cli"),
            os.getenv("MODEL_FILE", "/tmp/qwen.gguf"),
            args.solo, args.max_tareas)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"Respuestas que pasaron control de calidad: {informe['validos']}/{informe['total']}")
    return 0 if informe["validos"] == informe["total"] else 1


if __name__ == "__main__":
    sys.exit(main())
