"""Crea recibos SOLO tras archivar artefacto GitHub Actions.

Requiere token efímero con issues:write, jamás una clave de Gemini.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

from buzon_ficticio import (
    API, OWNER, RECEIPT_PREFIX, digest, find_receipt,
)


def receipts(report_path, artifact_id, token, requester=urllib.request.urlopen,
             get_receipt=find_receipt):
    if not token:
        raise ValueError("Falta token efímero GITHUB_TOKEN")
    if os.environ.get("GITHUB_REPOSITORY") != OWNER + "/DYSD":
        raise ValueError("Repositorio GitHub no coincide")
    if not os.environ.get("GITHUB_RUN_ID", "").isdigit():
        raise ValueError("Falta ID de corrida")
    run_id = int(os.environ["GITHUB_RUN_ID"])
    if type(artifact_id) is not int or artifact_id <= 0:
        raise ValueError("Artefacto no archivado")
    outdir = Path(report_path).parent
    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    if report.get("calidad_aprobada") is not False:
        raise ValueError("No marcar artefactos como aprobados")
    created = []
    for item in report["procesados"]:
        if item.get("run_id") != str(run_id):
            raise ValueError("El manifiesto pertenece a otra corrida")
        issue = item["issue"]
        if type(issue) is not int or issue <= 0:
            raise ValueError("Issue inválido")
        folder = outdir / ("issue_" + str(issue))
        hashes = item["departamentos_sha256"]
        if set(hashes) != {f"DEP-{i:02d}" for i in range(10)}:
            raise ValueError("No hay diez departamentos")
        for dep, sha in hashes.items():
            data = (folder / (dep + ".json")).read_text(encoding="utf-8")
            if digest(data) != sha:
                raise ValueError("Archivo alterado antes de publicar recibo")
        task = {"numero": issue, "entrada": {"folio": item["folio"]},
                "sha256_cuerpo": item["sha256_cuerpo"],
                "sha256_entrada": item["sha256_entrada"]}
        if get_receipt(task) is not None:
            continue
        body = RECEIPT_PREFIX + json.dumps({
            "folio": item["folio"], "issue": issue,
            "sha256_cuerpo": item["sha256_cuerpo"],
            "sha256_entrada": item["sha256_entrada"],
            "estado": "ARCHIVADO", "run_id": run_id,
            "artefacto_id": artifact_id,
            "calidad_aprobada": False,
        }, ensure_ascii=False, sort_keys=True)
        req = urllib.request.Request(
            API + f"/issues/{issue}/comments",
            data=json.dumps({"body": body}).encode("utf-8"),
            headers={"Accept": "application/vnd.github+json",
                     "Content-Type": "application/json",
                     "Authorization": "Bearer " + token,
                     "User-Agent": "SYSD-buzon-receipts-1.0"},
            method="POST",
        )
        with requester(req, timeout=20) as resp:
            status = getattr(resp, "status", 201)
            if status != 201:
                raise ValueError("GitHub no confirmó el comentario")
        created.append(issue)
    return created


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("uso: registrar_recibos.py RUTA_REPORTE ARTEFACTO_ID")
    try:
        result = receipts(sys.argv[1], int(sys.argv[2]), os.environ.get("GITHUB_TOKEN"))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit("RECIBO NO REGISTRADO: " + type(exc).__name__) from None
    print(json.dumps({"recibos_registrados": result}, ensure_ascii=False))
