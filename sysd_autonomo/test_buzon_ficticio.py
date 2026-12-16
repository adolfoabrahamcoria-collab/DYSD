"""Pruebas sin red del buzón de futuros trabajos ficticios de SYSD."""
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from buzon_ficticio import (
    PREFIX, RECEIPT_PREFIX, OWNER, digest, canonical, validate, run,
    find_receipt,
)
from registrar_recibos import receipts
from hab11_control_calidad import revisar_buzon

DATA = {"folio": "SYSD-SIM-20261209-002", "tipo": "ficticio",
        "categoria": "android_no_carga", "marca": "Samsung",
        "modelo": "DESCONOCIDO", "aprobado": True}
ISSUE = {
    "number": 12, "state": "open",
    "html_url": "https://github.com/adolfoabrahamcoria-collab/DYSD/issues/12",
    "user": {"login": OWNER},
    "body": PREFIX + canonical(DATA),
    "title": "SYSD-INTAKE-V1 piloto ficticio",
}


class FakeResponse(io.BytesIO):
    status = 201

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


class TestBuzon(unittest.TestCase):
    def getter(self, path):
        if "/issues?" in path:
            return [ISSUE]
        if "/issues/12/comments?" in path:
            return []
        raise AssertionError("Ruta GitHub inesperada: " + path)

    def test_caso_aprobado_ficticio(self):
        v = validate(ISSUE)
        self.assertEqual(v["numero"], 12)
        self.assertEqual(v["entrada"]["folio"], DATA["folio"])
        self.assertEqual(len(v["sha256_cuerpo"]), 64)

    def test_ignora_otros_issues(self):
        self.assertIsNone(validate(dict(ISSUE, body="Solicito ayuda")))
        with tempfile.TemporaryDirectory() as tmp:
            report = run(tmp, getter=lambda path: [dict(ISSUE, body="Sin formato")])
            self.assertEqual(report["total_procesados"], 0)

    def test_rechaza_datos_sensibles_o_no_autorizados(self):
        bad = [
            dict(DATA, nombre_cliente="Juan"),
            dict(DATA, aprobado=False),
            dict(DATA, tipo="real"),
            dict(DATA, categoria="reparar_cualquier_cosa"),
            dict(DATA, modelo="Galaxy A14"),
            dict(DATA, marca="Apple"),
            dict(DATA, folio="../../archivo"),
        ]
        for input_case in bad:
            with self.subTest(input_case=input_case), self.assertRaises(ValueError):
                validate(dict(ISSUE, body=PREFIX + canonical(input_case)))
        for change in ({"user": {"login": "desconocido"}},
                       {"state": "closed"}, {"pull_request": {"url": "u"}},
                       {"html_url": "https://otro.test"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate(dict(ISSUE, **change))

    def test_diez_borradores_e_integridad(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {"GITHUB_RUN_ID": "8520"}):
                report = run(tmp, getter=self.getter)
            self.assertEqual(report["total_procesados"], 1)
            base = Path(tmp) / "issue_12"
            self.assertEqual(len(list(base.glob("DEP-*.json"))), 10)
            manifest = report["procesados"][0]
            self.assertEqual(manifest["run_id"], "8520")
            for dep, sha in manifest["departamentos_sha256"].items():
                content = (base / f"{dep}.json").read_text(encoding="utf-8")
                self.assertEqual(sha, digest(content))
                data = json.loads(content)
                self.assertFalse(data["calidad_aprobada"])
            self.assertFalse(json.loads((base / "DEP-04.json").read_text())["datos"]["publicar_imprimir"])
            self.assertFalse(json.loads((base / "DEP-09.json").read_text())["datos"]["enviado"])

    def test_no_duplica_si_hay_recibo(self):
        receipt = {
            "folio": DATA["folio"], "issue": 12,
            "sha256_cuerpo": digest(ISSUE["body"]),
            "sha256_entrada": digest(canonical(DATA)),
            "estado": "ARCHIVADO", "run_id": 8500,
            "artefacto_id": 54200, "calidad_aprobada": False,
        }
        def getter(path):
            if "/issues?" in path:
                return [ISSUE]
            return [{"user": {"login": "github-actions[bot]"},
                     "body": RECEIPT_PREFIX + canonical(receipt)}]
        with tempfile.TemporaryDirectory() as tmp:
            report = run(tmp, getter=getter)
            self.assertEqual(report["total_sin_cambios"], 1)
            self.assertEqual(report["total_procesados"], 0)
            self.assertFalse((Path(tmp) / "issue_12").exists())

    def test_recibo_falso_no_suprime_caso(self):
        bad = {"folio": DATA["folio"], "issue": 12,
               "sha256_cuerpo": "0"*64,
               "sha256_entrada": digest(canonical(DATA)),
               "estado": "ARCHIVADO", "run_id": 5, "artefacto_id": 6}
        with tempfile.TemporaryDirectory() as tmp:
            def getter(path):
                if "/issues?" in path:
                    return [ISSUE]
                return [{"user": {"login": "github-actions[bot]"},
                         "body": RECEIPT_PREFIX + canonical(bad)}]
            report = run(tmp, getter=getter)
            self.assertEqual(report["total_procesados"], 1)

    def test_aisla_folios_duplicados_y_continua_con_folio_unico(self):
        issue2 = dict(ISSUE, number=13,
                      html_url="https://github.com/adolfoabrahamcoria-collab/DYSD/issues/13")
        data3 = dict(DATA, folio="SYSD-SIM-20261209-003")
        issue3 = dict(ISSUE, number=14,
                      html_url="https://github.com/adolfoabrahamcoria-collab/DYSD/issues/14",
                      body=PREFIX + canonical(data3))
        def getter(path):
            if "/issues?" in path:
                return [ISSUE, issue2, issue3]
            if "/comments?" in path:
                return []
            raise AssertionError(path)
        with tempfile.TemporaryDirectory() as tmp:
            report = run(tmp, getter=getter)
            self.assertEqual(report["total_procesados"], 1)
            self.assertEqual(report["total_rechazados"], 2)
            self.assertEqual(report["procesados"][0]["issue"], 14)
            self.assertFalse((Path(tmp) / "issue_12").exists())
            self.assertFalse((Path(tmp) / "issue_13").exists())
            self.assertTrue((Path(tmp) / "issue_14" / "manifiesto.json").exists())

            control = revisar_buzon(tmp)
            self.assertEqual(set(control["resultados"]), {"issue_14"})
            valido = control["resultados"]["issue_14"]
            self.assertEqual(valido["estado"], "APTO_PARA_REVISION_HUMANA")
            self.assertFalse(valido["aprobado_para_publicar"])

    def test_distintas_categorias_se_enrutan_sin_inventar_reparacion(self):
        from buzon_ficticio import make_departments
        for categoria, marca, especialista in (
            ("android_no_enciende", "Samsung", "DEP-01"),
            ("iphone_pantalla", "Apple", "DEP-03"),
            ("pc_lenta", "Computadora", "DEP-02"),
        ):
            with self.subTest(categoria=categoria):
                data = dict(DATA, categoria=categoria, marca=marca)
                issue = dict(ISSUE, body=PREFIX + canonical(data))
                task = validate(issue)
                self.assertIsNotNone(task)
                deps = make_departments(task)
                self.assertEqual(len(deps), 10)
                self.assertIsNone(deps["DEP-02"]["datos"]["precio_reparacion_mxn"])
                self.assertFalse(deps["DEP-04"]["datos"]["arte_final"])
                self.assertFalse(deps["DEP-09"]["datos"]["enviado"])
                if especialista == "DEP-03":
                    self.assertEqual(deps["DEP-01"]["datos"]["tipo"], "NO_APLICA")
                if especialista != "DEP-03":
                    self.assertEqual(deps["DEP-03"]["datos"]["tipo"], "NO_APLICA")

    def test_recibo_despues_de_archivar_y_no_antes(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {"GITHUB_RUN_ID": "8520",
                                         "GITHUB_REPOSITORY": OWNER + "/DYSD"}):
                run(tmp, getter=self.getter)
                posts = []
                def sender(req, timeout=20):
                    posts.append((req.full_url, json.loads(req.data.decode("utf-8"))["body"]))
                    return FakeResponse(b'{"id":123}')
                created = receipts(Path(tmp) / "estado_buzon.json", 100000, "FAKE",
                                   requester=sender, get_receipt=lambda task: None)
                self.assertEqual(created, [12])
                self.assertEqual(len(posts), 1)
                self.assertTrue(posts[0][1].startswith(RECEIPT_PREFIX))
                self.assertIn('"artefacto_id": 100000', posts[0][1])
                with self.assertRaises(ValueError):
                    receipts(Path(tmp) / "estado_buzon.json", 0, "FAKE",
                             requester=sender, get_receipt=lambda task: None)
                (Path(tmp) / "issue_12" / "DEP-01.json").write_text("{}")
                with self.assertRaises(ValueError):
                    receipts(Path(tmp) / "estado_buzon.json", 100000, "FAKE",
                             requester=sender, get_receipt=lambda task: None)
                self.assertEqual(len(posts), 1)


if __name__ == "__main__":
    unittest.main()
