#!/usr/bin/env python3
"""Buzón SYSD: recepción, validación, deduplicación y enrutamiento sin API."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

BASE = Path(__file__).resolve().parents[1]
DEPTOS = ("direccion", "android", "moviles", "iphone", "diseno", "resumen",
          "datos", "fechas", "puntos", "charla")
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,95}$")
CLAVES = ("de", "para", "asunto", "texto", "responde_a")
SENSIBLES = (
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    re.compile(r"(?<!\d)(?:\d[ .()\-]*){9}\d(?!\d)"),
    re.compile(r"(?<!\d)\d{15}(?!\d)"),
    re.compile(r"(?i)\b(?:gh[pousr]_|github_pat_|sk-[A-Za-z0-9])"),
)


def validar(m):
    if not isinstance(m, dict):
        raise ValueError("Mensaje debe ser un objeto JSON")
    if not isinstance(m.get("id"), str) or not ID.fullmatch(m["id"]):
        raise ValueError("ID inválido")
    if m.get("de") not in DEPTOS or m.get("para") not in DEPTOS:
        raise ValueError("Remitente o destinatario no reconocido")
    for campo, maximo in (("asunto", 180), ("texto", 4000)):
        valor = m.get(campo)
        if not isinstance(valor, str) or not valor.strip() or len(valor) > maximo:
            raise ValueError("Campo inválido: " + campo)
    # Rechazo mínimo para repo público. No reemplaza la revisión humana.
    contenido_publico = "\n".join(
        valor for clave, valor in m.items()
        if isinstance(valor, str) and clave not in {"id", "fecha", "responde_a"}
    )
    if any(p.search(contenido_publico) for p in SENSIBLES):
        raise ValueError("Posibles datos personales o credenciales: no publicar")
    responde = m.get("responde_a")
    if responde is not None and (not isinstance(responde, str) or not ID.fullmatch(responde)):
        raise ValueError("responde_a inválido")
    try:
        fecha = datetime.fromisoformat(m["fecha"].replace("Z", "+00:00"))
        if fecha.tzinfo is None:
            raise ValueError("Falta zona horaria")
    except (ValueError, KeyError, AttributeError, TypeError) as e:
        raise ValueError("Fecha ISO 8601 inválida") from e
    return m


def huella(m):
    contenido = {k: m.get(k) or "" for k in CLAVES}
    return hashlib.sha256(json.dumps(contenido, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()


def estado_de(root, mid):
    """Estado derivado de evidencia persistida; INEXISTENTE si no hay entrada."""
    if not isinstance(mid, str) or not ID.fullmatch(mid):
        raise ValueError("ID inválido")
    carpeta = Path(root) / "buzon"
    if not (carpeta / "entradas" / (mid + ".json")).is_file():
        return "INEXISTENTE"
    revision = carpeta / "revisiones" / (mid + ".json")
    if revision.is_file():
        try:
            datos = json.loads(revision.read_text(encoding="utf-8"))
            if (datos.get("id") == mid
                    and datos.get("decision") in {"ACEPTADA", "RECHAZADA"}
                    and isinstance(datos.get("por"), str)
                    and datos["por"].strip()):
                return "REVISADO"
        except (OSError, ValueError, AttributeError):
            pass
    if (carpeta / "respuestas" / ("re-" + mid + ".json")).is_file():
        return "RESPONDIDO"
    if (carpeta / "errores" / (mid + ".json")).is_file():
        return "ERROR"
    return "NUEVO"


def guardar(root, mensaje):
    validar(mensaje)
    entradas = Path(root) / "buzon" / "entradas"
    entradas.mkdir(parents=True, exist_ok=True)
    marca = huella(mensaje)
    for archivo in sorted(entradas.glob("*.json")):
        try:
            existente = validar(json.loads(archivo.read_text(encoding="utf-8")))
        except (OSError, ValueError, TypeError) as exc:
            print(f"ADVERTENCIA: entrada inválida ignorada: {archivo.name}", file=sys.stderr)
            continue
        if huella(existente) == marca:
            return {"estado": "DUPLICADO", "id": existente["id"]}
        if existente["id"] == mensaje["id"]:
            raise ValueError("Conflicto: mismo ID y contenido diferente")
    destino = entradas / (mensaje["id"] + ".json")
    with destino.open("x", encoding="utf-8") as f:
        json.dump(mensaje, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return {"estado": "REGISTRADO", "id": mensaje["id"]}


def procesar(root, salida=None):
    root = Path(root)
    entrada = root / "buzon" / "entradas"
    out = Path(salida) if salida else root / "salida_buzon"
    out.mkdir(parents=True, exist_ok=True)
    marcas = {}
    respuestas = []
    for ruta in sorted(entrada.glob("*.json")) if entrada.exists() else []:
        try:
            m = validar(json.loads(ruta.read_text(encoding="utf-8")))
            if m["id"] != ruta.stem:
                raise ValueError("Nombre e ID no coinciden")
            hash_ = huella(m)
            if hash_ in marcas:
                respuesta = {"id": m["id"], "estado": "DUPLICADO",
                             "duplicado_de": marcas[hash_]}
            else:
                marcas[hash_] = m["id"]
                respuesta = {"id": m["id"], "de": m["de"], "para": m["para"],
                             "asunto": m["asunto"], "responde_a": m.get("responde_a"),
                             "hash": hash_, "estado": "PENDIENTE_TRABAJO",
                             "nota": "Enrutado; no se afirma respuesta ni ejecución."}
        except (OSError, ValueError) as e:
            respuesta = {"id": ruta.stem, "estado": "ERROR_VALIDACION", "detalle": str(e)}
        respuestas.append(respuesta)
        (out / (ruta.stem + ".json")).write_text(
            json.dumps(respuesta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    resumen = {"tipo": "buzon_sin_api", "total": len(respuestas),
               "enrutados": sum(x["estado"] == "PENDIENTE_TRABAJO" for x in respuestas),
               "duplicados": sum(x["estado"] == "DUPLICADO" for x in respuestas),
               "errores": sum(x["estado"] == "ERROR_VALIDACION" for x in respuestas),
               "resultados": respuestas}
    (out / "resumen.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return resumen


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=BASE)
    cmds = p.add_subparsers(dest="cmd", required=True)
    cmds.add_parser("procesar").add_argument("--salida", type=Path)
    cmds.add_parser("enviar").add_argument("archivo", type=Path)
    a = p.parse_args()
    try:
        salida = procesar(a.root, a.salida) if a.cmd == "procesar" else guardar(
            a.root, json.loads(a.archivo.read_text(encoding="utf-8")))
        print(json.dumps(salida, ensure_ascii=False, indent=2))
        return 1 if salida.get("errores", 0) else 0
    except (OSError, ValueError) as e:
        print("ERROR: " + str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
