"""Genera un estado público mínimo de tareas SYSD a partir de archivos persistidos."""
import argparse
import json
from pathlib import Path
from buzon import estado_de, validar

BASE = Path(__file__).resolve().parents[1]
ESTADOS = ("NUEVO", "RESPONDIDO", "ERROR", "REVISADO", "INVALIDO")


def generar_estado(root=BASE):
    root = Path(root)
    entradas = root / "buzon" / "entradas"
    mensajes = []
    conteos = {e: 0 for e in ESTADOS}
    for archivo in sorted(entradas.glob("*.json")) if entradas.is_dir() else []:
        try:
            msg = validar(json.loads(archivo.read_text(encoding="utf-8")))
            if msg["id"] != archivo.stem:
                raise ValueError("ID no coincide con archivo")
            estado = estado_de(root, msg["id"])
            item = {"id": msg["id"], "para": msg["para"], "estado": estado}
        except (OSError, ValueError, TypeError, AttributeError, KeyError):
            estado = "INVALIDO"
            item = {"id": archivo.stem, "estado": estado}
        conteos[estado] += 1
        mensajes.append(item)
    return {"sistema": "SYSD", "fuente": "archivos_persistidos",
            "publico": True, "total": len(mensajes),
            "conteos": conteos, "mensajes": mensajes}


def escribir_estado(root=BASE, salida=None):
    root = Path(root)
    destino = Path(salida) if salida else root / "coordinacion" / "estado.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    estado = generar_estado(root)
    destino.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
    return estado


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=BASE)
    p.add_argument("--salida", type=Path)
    args = p.parse_args()
    estado = escribir_estado(args.root, args.salida)
    print(json.dumps({"total": estado["total"], "conteos": estado["conteos"]},
                     ensure_ascii=False))
