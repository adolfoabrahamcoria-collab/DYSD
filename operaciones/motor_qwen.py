"""Qwen local para SYSD: devuelve (éxito, respuesta, diagnóstico), sin API."""
import os
import re
import subprocess

def limpiar(raw, prompt):
    raw = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", raw)
    if "\n> " not in raw:
        return ""
    salida = raw.split("\n> ", 1)[-1]
    if " ... (truncated)\n" in salida:
        salida = salida.rsplit(" ... (truncated)\n", 1)[-1]
    elif prompt in salida:
        salida = salida.rsplit(prompt, 1)[-1]
    elif "FIN DEL MENSAJE" in salida:
        salida = salida.rsplit("FIN DEL MENSAJE", 1)[-1]
    else:
        return ""
    return re.split(r"\n\s*Exiting\.\.\.", salida, maxsplit=1)[0].strip()

def consultar(prompt: str) -> tuple[bool, str, dict]:
    cmd = [
        os.getenv("LLAMA_CLI", "/tmp/llama.cpp/build/bin/llama-cli"),
        "-m", os.getenv("MODEL_FILE", "/tmp/qwen.gguf"),
        "-p", prompt, "-n", "260", "-c", "3072", "-t", "4",
        "--single-turn", "--simple-io", "--no-display-prompt",
        "--no-show-timings", "--reasoning", "off", "--temp", "0.3",
    ]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=110, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, "", {"error": str(e)[:250], "motivo": "ejecucion"}
    limpio = limpiar(p.stdout, prompt)
    marcadores = ("Loading model", "available commands", "[Start thinking]",
                  "<think>", "Exiting...", "▄▄", "FIN DEL MENSAJE")
    ok = p.returncode == 0 and 60 <= len(limpio) <= 2000 and not any(x in limpio for x in marcadores)
    diag = {"returncode": p.returncode, "longitud": len(limpio),
            "stderr_final": p.stderr[-500:], "salida_valida": ok}
    return ok, limpio if ok else "", diag
