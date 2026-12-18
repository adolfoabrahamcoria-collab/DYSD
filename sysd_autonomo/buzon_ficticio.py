"""Buzón de simulaciones aprobadas de SYSD, sin LLM ni datos personales.

Solo acepta issues creados por OWNER con bloque JSON estructurado explícito.
Ningún texto de un issue se ejecuta como instrucción. No publica ni escribe
comentarios: esa acción ocurre únicamente DESPUÉS de archivar artefactos.
"""
import argparse
import hashlib
import json
import os
import re
import urllib.request
from pathlib import Path

OWNER = "adolfoabrahamcoria-collab"
REPO = OWNER + "/DYSD"
PREFIX = "SYSD-INTAKE-V1\n"
RECEIPT_PREFIX = "SYSD-BUZON-RECIBO-v1\n"
API = "https://api.github.com/repos/" + REPO
FIELDS = {"folio", "tipo", "categoria", "marca", "modelo", "aprobado"}
CATEGORIES = {
    "android_no_carga": ("Samsung", "No carga", "DEP-01"),
    "android_no_enciende": ("Samsung", "No enciende", "DEP-01"),
    "iphone_pantalla": ("Apple", "Pantalla dañada", "DEP-03"),
    "pc_lenta": ("Computadora", "Lentitud", "DEP-02"),
}
PENDING = "BORRADOR_PENDIENTE_REVISION"


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def get_json(path, urlopen=urllib.request.urlopen):
    req = urllib.request.Request(
        API + path,
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "SYSD-buzon-ficticio-1.0"},
        method="GET",
    )
    token = os.environ.get("SYSD_ISSUES_TOKEN")
    if token:
        req.add_unredirected_header("Authorization", "Bearer " + token)
    with urlopen(req, timeout=20) as r:
        return json.loads(r.read(700000).decode("utf-8"))


def validate(issue):
    """La salida None significa 'issue no marcado para esta bandeja'."""
    if not isinstance(issue, dict):
        raise ValueError("Issue inválido")
    body = issue.get("body") or ""
    if not isinstance(body, str):
        raise ValueError("Cuerpo no textual")
    if not body.startswith(PREFIX):
        return None
    if issue.get("pull_request"):
        raise ValueError("No aceptar PR como encargo")
    if issue.get("state") != "open":
        raise ValueError("Issue cerrado")
    number = issue.get("number")
    if type(number) is not int or number <= 0:
        raise ValueError("Número de issue inválido")
    if issue.get("html_url") != f"https://github.com/{REPO}/issues/{number}":
        raise ValueError("URL no corresponde al repositorio")
    if (issue.get("user") or {}).get("login") != OWNER:
        raise ValueError("Solo acepta encargos publicados por dirección")
    if len(body) > 1600:
        raise ValueError("Entrada demasiado extensa")
    try:
        payload = json.loads(body[len(PREFIX):].strip())
    except (ValueError, TypeError) as exc:
        raise ValueError("JSON de ingreso inválido") from exc
    if not isinstance(payload, dict) or set(payload) != FIELDS:
        raise ValueError("Campos extras o faltantes")
    if type(payload.get("aprobado")) is not bool or payload["aprobado"] is not True:
        raise ValueError("Sin aprobación expresa para simulación")
    if payload.get("tipo") != "ficticio":
        raise ValueError("Solo simulaciones ficticias")
    if payload.get("categoria") not in CATEGORIES:
        raise ValueError("Categoría no autorizada")
    if payload.get("modelo") != "DESCONOCIDO":
        raise ValueError("Modelo debe permanecer desconocido")
    if payload.get("marca") != CATEGORIES[payload["categoria"]][0]:
        raise ValueError("Marca no compatible con categoría")
    if not isinstance(payload.get("folio"), str) or not re.fullmatch(
            r"SYSD-SIM-[0-9]{8}-[0-9]{3}", payload["folio"]):
        raise ValueError("Folio no válido")
    return {
        "numero": number,
        "url": issue["html_url"],
        "sha256_cuerpo": digest(body),
        "sha256_entrada": digest(canonical(payload)),
        "entrada": payload,
    }


def list_issues(getter=get_json):
    """Paginación acotada. No perder registros por asumir una sola página."""
    result = []
    for page in range(1, 6):
        batch = getter(f"/issues?state=open&per_page=100&page={page}")
        if not isinstance(batch, list):
            raise ValueError("Lista de issues no válida")
        result.extend(batch)
        if len(batch) < 100:
            return result
    raise ValueError("Límite de paginación; revisión humana requerida")


def find_receipt(task, getter=get_json):
    number = task["numero"]
    for page in range(1, 6):
        batch = getter(f"/issues/{number}/comments?per_page=100&page={page}")
        if not isinstance(batch, list):
            raise ValueError("Lista de recibos inválida")
        for item in batch:
            if not isinstance(item, dict) or (item.get("user") or {}).get("login") not in (
                    OWNER, "github-actions[bot]"):
                continue
            body = item.get("body") or ""
            if not isinstance(body, str) or not body.startswith(RECEIPT_PREFIX):
                continue
            try:
                receipt = json.loads(body[len(RECEIPT_PREFIX):])
            except (TypeError, ValueError):
                continue
            if not isinstance(receipt, dict):
                continue
            if (receipt.get("folio") == task["entrada"]["folio"]
                and type(receipt.get("issue")) is int
                and receipt["issue"] == number
                and receipt.get("sha256_cuerpo") == task["sha256_cuerpo"]
                and receipt.get("sha256_entrada") == task["sha256_entrada"]
                and receipt.get("estado") == "ARCHIVADO"
                and type(receipt.get("run_id")) is int and receipt["run_id"] > 0
                and type(receipt.get("artefacto_id")) is int
                and receipt["artefacto_id"] > 0):
                return receipt
        if len(batch) < 100:
            return None
    raise ValueError("Demasiados comentarios; no generar duplicados")


def make_departments(task):
    e = task["entrada"]
    brand, symptom, specialist = CATEGORIES[e["categoria"]]
    headline = f"Simulación interna: {brand}, {symptom.lower()}, modelo DESCONOCIDO."
    plans = {
        "DEP-00": {"tipo": "direccion", "caso": headline,
                   "estado": "Solo simulación; toda acción externa requiere revisión"},
        "DEP-01": {"tipo": "diagnostico_android" if specialist == "DEP-01" else "NO_APLICA",
                   "reportado": symptom if specialist == "DEP-01" else None,
                   "observado": [], "mediciones": None, "diagnostico_confirmado": False,
                   "plan": ["Identificar equipo", "Inspección visual y seguridad",
                            "Probar accesorios compatibles solo si es seguro"] if specialist == "DEP-01" else []},
        "DEP-02": {"tipo": "recepcion", "marca": brand, "modelo": "DESCONOCIDO",
                   "falla_reportada": symptom, "pruebas_taller": [],
                   "precio_reparacion_mxn": None, "cotizacion": "PENDIENTE"},
        "DEP-03": {"tipo": "diagnostico_iphone" if specialist == "DEP-03" else "NO_APLICA",
                   "modelo": "DESCONOCIDO",
                   "advertencia": "Proteger componentes emparejados; no restaurar sin autorización"
                   if specialist == "DEP-03" else None, "inspeccion": "PENDIENTE"},
        "DEP-04": {"tipo": "brief_visual", "paleta": ["crema", "café", "dorado"],
                   "arte_final": False, "publicar_imprimir": False,
                   "emblema_oficial": "PENDIENTE_VERIFICACION"},
        "DEP-05": {"tipo": "resumen", "texto": headline,
                   "estado": "Caso ficticio sin pruebas físicas"},
        "DEP-06": {"tipo": "datos", "folio": e["folio"], "marca": brand,
                   "modelo": "DESCONOCIDO", "sintoma": symptom, "cliente": None,
                   "precio": None, "mediciones": None},
        "DEP-07": {"tipo": "fechas", "fundacion_sysd": "2026-09-01",
                   "fecha_caso": e["folio"][9:17], "fecha_prueba_fisica": None},
        "DEP-08": {"tipo": "puntos_criticos", "sin_pruebas": True,
                   "pendientes": ["Identificación", "Inspección", "Autorización", "Tarifario"]},
        "DEP-09": {"tipo": "borrador_atencion_NO_ENVIADO", "enviado": False,
                   "mensaje": "Se requiere inspección para confirmar la falla y cotizar la reparación."},
    }
    return {dept: {
        "folio": e["folio"], "issue": number if (number := task["numero"]) else None,
        "departamento": dept, "estado": PENDING, "calidad_aprobada": False,
        "origen": task["url"], "datos": plans[dept],
    } for dept in sorted(plans)}


def run(outdir, getter=get_json, max_tasks=5):
    outdir = Path(outdir)
    all_issues = list_issues(getter)
    validated = []
    errors = []
    for issue in all_issues:
        try:
            task = validate(issue)
            if task is not None:
                validated.append(task)
        except (ValueError, TypeError) as exc:
            if isinstance(issue, dict) and str(issue.get("body") or "").startswith(PREFIX):
                errors.append({"issue": issue.get("number"), "error": str(exc)})
    # Aislar todos los folios en conflicto sin bloquear encargos independientes.
    counts = {}
    for task in validated:
        folio = task["entrada"]["folio"]
        counts[folio] = counts.get(folio, 0) + 1
    unique = []
    for task in validated:
        folio = task["entrada"]["folio"]
        if counts[folio] > 1:
            errors.append({"issue": task["numero"], "error": "Folio duplicado entre issues; requiere revisión humana"})
        else:
            unique.append(task)
    validated = unique
    pending = []
    skipped = []
    for task in validated:
        if find_receipt(task, getter) is None:
            pending.append(task)
        else:
            skipped.append({"issue": task["numero"], "folio": task["entrada"]["folio"],
                            "estado": "SIN_CAMBIOS"})
    if len(pending) > max_tasks:
        raise ValueError("Exceso de encargos; no procesar parcialmente")
    outdir.mkdir(parents=True, exist_ok=True)
    produced = []
    for task in pending:
        issue_dir = outdir / ("issue_" + str(task["numero"]))
        if issue_dir.exists():
            raise ValueError("Destino existente; no sobrescribir")
        issue_dir.mkdir()
        deps = make_departments(task)
        hashes = {}
        for name, content in deps.items():
            data = json.dumps(content, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            (issue_dir / (name + ".json")).write_text(data, encoding="utf-8")
            hashes[name] = digest(data)
        manifest = {"folio": task["entrada"]["folio"], "issue": task["numero"],
                    "sha256_cuerpo": task["sha256_cuerpo"],
                    "sha256_entrada": task["sha256_entrada"],
                    "run_id": os.environ.get("GITHUB_RUN_ID", "PRUEBA_LOCAL"),
                    "commit": os.environ.get("GITHUB_SHA", "NO_VERIFICADO"),
                    "estado": PENDING, "departamentos_sha256": hashes,
                    "calidad_aprobada": False, "motor": "Reglas Python; no IA externa"}
        (issue_dir / "manifiesto.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        produced.append(manifest)
    report = {"procesados": produced, "sin_cambios": skipped, "rechazados": errors,
              "total_procesados": len(produced), "total_sin_cambios": len(skipped),
              "total_rechazados": len(errors), "calidad_aprobada": False}
    (outdir / "estado_buzon.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--salida", default=str(Path(__file__).parent / "salida_buzon"))
    args = parser.parse_args()
    try:
        report = run(args.salida)
    except (ValueError, OSError, TypeError) as exc:
        raise SystemExit(f"BUZON BLOQUEADO: {type(exc).__name__}: {exc}") from None
    print(json.dumps({k: report[k] for k in (
        "total_procesados", "total_sin_cambios", "total_rechazados")}, ensure_ascii=False))
