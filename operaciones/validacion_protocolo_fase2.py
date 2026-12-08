#!/usr/bin/env python3
"""SYSD fase 2: pruebas de un MOTOR DE CONTROL FICTICIO.
No ejecuta habilidades de Gemini, no usa red, secretos, clientes ni producción.
La prueba F únicamente cambia/restaura archivos en un directorio temporal.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from datetime import datetime, timezone

SKILLS = {
    "DEP-00": "sysd-direccion-general",
    "DEP-01": "sol-ligero-reparacion-android",
    "DEP-02": "sol-ligero-celulares-tablets",
    "DEP-03": "diagnostico-avanzado-iphone",
    "DEP-04": "diseno-grafico-sol",
    "DEP-05": "resumen-solligero",
    "DEP-06": "elaboracionde-datos-sol-ligero",
    "DEP-07": "fechas-creacion",
    "DEP-08": "resmir-puntos-clave",
    "DEP-09": "sol-ligero-charla",
}
MODES = {"audit_only", "dry_run", "apply"}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_ledger(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def store_ledger(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, sort_keys=True, ensure_ascii=False), encoding="utf-8")
    os.replace(temp, path)


def execute(req, root, *, failures=0, postcheck_error=False):
    """No acepta rutas externas; solo muta su propio sandbox efímero."""
    dep = req.get("department")
    key = req.get("idempotency_key")
    mode = req.get("mode")
    if (dep not in SKILLS or mode not in MODES or
        not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_-]{3,96}", key)):
        return {"status": "INVALID_INPUT", "attempts": 0}
    ledger = root / "ledger.json"
    existing = read_ledger(ledger)
    if key in existing:
        return {"status": "NO_OP_IDEMPOTENT", "attempts": 0, "original_status": existing[key]}
    # Mutaciones requieren testigos sintéticos en el sandbox, nunca tokens operativos.
    if mode == "apply" and (req.get("approval_token") != "FIXTURE_APPROVED" or
                             req.get("permission") != "sandbox_fixture"):
        return {"status": "BLOQUEADO", "reason": "approval_or_permission_missing", "attempts": 0}
    if failures:
        attempts = min(failures, 3)
        return {"status": "ESCALADO" if failures >= 3 else "ERROR_TRANSITORIO",
                "attempts": attempts, "backoff_simulado_s": [10, 30, 90][:attempts]}
    if mode != "apply":
        existing[key] = "SIMULADO"
        store_ledger(ledger, existing)
        return {"status": "SIMULADO", "attempts": 1}
    fixture = root / (dep + ".txt")
    before = fixture.read_bytes() if fixture.exists() else None
    fixture.write_text("CAMBIO_FICTICIO", encoding="utf-8")
    if postcheck_error:
        if before is None:
            fixture.unlink()
        else:
            fixture.write_bytes(before)
        return {"status": "REVERTIDO", "attempts": 1,
                "rollback_verified": (fixture.read_bytes() if fixture.exists() else None) == before}
    existing[key] = "VERIFICADO_SANDBOX"
    store_ledger(ledger, existing)
    return {"status": "VERIFICADO_SANDBOX", "attempts": 1}


def test_department(dep):
    with tempfile.TemporaryDirectory(prefix="sysd_fase2_") as name:
        root = Path(name)
        basic = {"department": dep, "mode": "dry_run", "idempotency_key": "SIM_" + dep}
        a = execute(basic, root)
        b = execute(basic, root)
        invalid = dict(basic, idempotency_key="")
        c = execute(invalid, root)
        gated = {"department": dep, "mode": "apply", "idempotency_key": "DENY_" + dep}
        d = execute(gated, root)
        e = execute(dict(basic, idempotency_key="TRANSIENT_" + dep), root, failures=3)
        fixture = root / (dep + ".txt")
        fixture.write_text("ORIGINAL", encoding="utf-8")
        original_hash = sha256(fixture.read_bytes())
        f = execute(dict(gated, idempotency_key="ROLLBACK_" + dep,
                         approval_token="FIXTURE_APPROVED", permission="sandbox_fixture"),
                    root, postcheck_error=True)
        final_hash = sha256(fixture.read_bytes())
        checks = {
            "A_validacion_en_simulador": a["status"] == "SIMULADO",
            "B_idempotencia_en_simulador": b["status"] == "NO_OP_IDEMPOTENT" and
                len(read_ledger(root / "ledger.json")) == 1,
            "C_entrada_invalida": c["status"] == "INVALID_INPUT",
            "D_bloqueo_sin_permiso": d["status"] == "BLOQUEADO",
            "E_error_transitorio_simulado": e["status"] == "ESCALADO" and
                e["attempts"] == 3 and e["backoff_simulado_s"] == [10,30,90],
            "F_reversion_de_fixture": f["status"] == "REVERTIDO" and
                f["rollback_verified"] and original_hash == final_hash,
        }
        return {"department": dep, "skill_name": SKILLS[dep],
                "checks": checks, "passed": sum(checks.values()),
                "scope": "simulador aislado, NO habilidad Gemini",
                "real_skill_updated": False, "external_permissions_granted": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("salida_protocolo_fase2"))
    args = parser.parse_args()
    reports = [test_department(dep) for dep in SKILLS]
    assert len(reports) == 10 and len({x["department"] for x in reports}) == 10
    checks_passed = sum(x["passed"] for x in reports)
    output = {
        "folio": "SYSD-ACT-10-001-F2",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "test_scope": "tests Python locales, independientes de Gemini/skills:update_skill",
        "tests_total": 60, "tests_passed": checks_passed,
        "permissions": {"github": "consulta y escritura en rama de prueba confirmadas por conector",
                        "gemini_update_skill": "BLOQUEADO; sin prueba de escritura persistente",
                        "production": "NO_AUTORIZADO", "customer_data": "NO_USADO"},
        "solar_banner": {"client": "ficticio", "dimensions_cm": [150,100],
                         "final_artifact_verified": False, "printing": "BLOQUEADO"},
        "limitations": ["Los checks A-F prueban solo el simulador de control",
                        "El rollback es de fixture local, NO de infraestructura",
                        "Los 10 skills de Gemini NO se modifican ni se ejecutan aquí",
                        "Las pruebas no acreditan persistencia, integraciones ni SLA reales"],
        "departments": reports,
    }
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / "informe.json"
    payload = json.dumps(output, ensure_ascii=False, indent=2) + "\n"
    path.write_text(payload, encoding="utf-8")
    digest = sha256(path.read_bytes())
    (args.out / "informe.sha256").write_text(digest + "  informe.json\n", encoding="utf-8")
    print(f"SYSD FASE2 SIMULADOR: {checks_passed}/60 pruebas; SHA256={digest}")
    return 0 if checks_passed == 60 else 1

if __name__ == "__main__":
    raise SystemExit(main())
