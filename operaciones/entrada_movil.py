"""Entrada manual segura para el buzón público de SYSD; sin API externa."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import sys
from uuid import uuid4

from buzon import DEPTOS, guardar

BASE = Path(__file__).resolve().parents[1]
DEPARTAMENTOS = set(DEPTOS) - {"direccion"}


def crear_entrada(root, departamento, asunto, texto, confirmar_publico):
    """No admitir datos de clientes. La confirmación no sustituye las validaciones."""
    if confirmar_publico is not True:
        raise ValueError("Debes confirmar que el contenido puede ser público")
    if departamento not in DEPARTAMENTOS:
        raise ValueError("Departamento no permitido")
    if not isinstance(texto, str) or len(texto) > 1300:
        raise ValueError("Máximo 1300 caracteres para evitar truncamiento silencioso")
    mensaje = {
        "id": "dg-" + uuid4().hex[:16],
        "de": "direccion",
        "para": departamento,
        "asunto": asunto,
        "texto": texto,
        "fecha": datetime.now(timezone.utc).isoformat(),
        "autorizar_registro_publico": True,
        "datos_clientes": False
    }
    return guardar(Path(root), mensaje)


if __name__ == "__main__":
    try:
        resultado = crear_entrada(
            BASE, os.environ["DEPARTAMENTO"],
            os.environ["ASUNTO"], os.environ["MENSAJE"],
            os.environ.get("CONFIRMADO", "").lower() == "true")
        # No imprimir asunto/texto ni secretos en los logs.
        print(json.dumps(resultado, ensure_ascii=False))
        gh_output = os.environ.get("GITHUB_OUTPUT")
        if gh_output:
            with open(gh_output, "a", encoding="utf-8") as f:
                f.write("nuevo=" + ("true" if resultado["estado"] == "REGISTRADO" else "false") + "\n")
                f.write("mensaje_id=" + resultado["id"] + "\n")
    except (KeyError, ValueError, OSError) as exc:
        # No volcar datos aportados por el usuario en logs.
        print("ERROR: solicitud rechazada por validación de entrada pública", file=sys.stderr)
        sys.exit(1)
