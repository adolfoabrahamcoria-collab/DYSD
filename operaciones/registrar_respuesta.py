"""Guarda en GitHub únicamente respuestas internas autorizadas para registro público."""
import argparse
import json
from pathlib import Path
import re
import sys
from buzon import validar

BASE = Path(__file__).resolve().parents[1]
SAFE = re.compile(r"^re-([A-Za-z0-9][A-Za-z0-9_-]{0,95})\.json$")

def registrar(root=BASE, artefactos=None):
    root = Path(root)
    artefactos = Path(artefactos) if artefactos else root / "salida_respuestas"
    carpeta = root / "buzon" / "respuestas"
    errores = root / "buzon" / "errores"
    carpeta.mkdir(parents=True, exist_ok=True)
    errores.mkdir(parents=True, exist_ok=True)
    nuevos, omitidos = [], []
    for archivo in sorted(artefactos.glob("re-*.json")):
        match = SAFE.fullmatch(archivo.name)
        if not match:
            omitidos.append({"archivo": archivo.name, "motivo": "nombre_no_permitido"})
            continue
        origen = root / "buzon" / "entradas" / (match.group(1) + ".json")
        if not origen.is_file():
            omitidos.append({"archivo": archivo.name, "motivo": "sin_entrada"})
            continue
        msg = validar(json.loads(origen.read_text(encoding="utf-8")))
        if msg.get("autorizar_registro_publico") is not True or msg.get("datos_clientes") is not False:
            omitidos.append({"archivo": archivo.name, "motivo": "sin_autorizacion_publica"})
            continue
        resp = json.loads(archivo.read_text(encoding="utf-8"))
        if resp.get("estado") == "ERROR_QWEN":
            if (resp.get("id") != archivo.stem
                    or resp.get("responde_a") != msg["id"]
                    or resp.get("de") != msg["para"]
                    or resp.get("para") != "direccion"
                    or resp.get("modelo") != "Qwen3-0.6B-Q8_0"
                    or "texto" in resp):
                omitidos.append({"archivo": archivo.name, "motivo": "error_no_validado"})
                continue
            destino_error = errores / (msg["id"] + ".json")
            if destino_error.exists():
                omitidos.append({"archivo": archivo.name, "motivo": "error_ya_registrado"})
                continue
            # No publicar stdout, rutas ni credenciales potencialmente presentes en diag.
            registro = {"id": msg["id"], "responde_a": msg["id"],
                        "estado": "ERROR_QWEN", "modelo": "Qwen3-0.6B-Q8_0",
                        "diagnostico": "Fallo del motor: consultar logs y artefacto de Actions"}
            with destino_error.open("x", encoding="utf-8") as f:
                json.dump(registro, f, ensure_ascii=False, indent=2)
                f.write("\n")
            nuevos.append(str(destino_error.relative_to(root)))
            continue
        if (
            resp.get("id") != archivo.stem
            or resp.get("responde_a") != msg["id"]
            or resp.get("de") != msg["para"]
            or resp.get("para") != "direccion"
            or resp.get("estado") != "PENDIENTE_REVISION_HUMANA"
            or resp.get("modelo") != "Qwen3-0.6B-Q8_0"
            or not isinstance(resp.get("texto"), str)
            or not 60 <= len(resp["texto"]) <= 2000
        ):
            omitidos.append({"archivo": archivo.name, "motivo": "respuesta_no_validada"})
            continue
        destino = carpeta / archivo.name
        if destino.exists():
            omitidos.append({"archivo": archivo.name, "motivo": "ya_registrado"})
            continue
        with destino.open("x", encoding="utf-8") as f:
            json.dump(resp, f, ensure_ascii=False, indent=2)
            f.write("\n")
        nuevos.append(str(destino.relative_to(root)))
    print(json.dumps({"nuevos": nuevos, "omitidos": omitidos}, ensure_ascii=False))
    return nuevos

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=BASE)
    parser.add_argument("--artefactos", type=Path)
    args = parser.parse_args()
    try:
        registrar(args.root, args.artefactos)
    except (OSError, ValueError) as e:
        print("ERROR: " + str(e), file=sys.stderr)
        sys.exit(1)
