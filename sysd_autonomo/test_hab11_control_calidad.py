"""Pruebas de HAB-11 sin acceso a red ni datos reales."""
import json
import tempfile
from shutil import copytree
import unittest
from pathlib import Path

from hab11_control_calidad import revisar_caso, revisar_buzon


class TestHab11(unittest.TestCase):
    def crear(self, raiz):
        caso = Path(raiz) / "issue_12"
        caso.mkdir()
        for i in range(10):
            dep = f"DEP-{i:02d}"
            datos = {"tipo": "simulacion"}
            if i == 4:
                datos["publicar_imprimir"] = False
            if i == 9:
                datos["enviado"] = False
            (caso / f"{dep}.json").write_text(json.dumps({
                "folio": "SYSD-SIM-20261209-002", "issue": 12,
                "departamento": dep, "estado": "BORRADOR_PENDIENTE_REVISION",
                "calidad_aprobada": False, "origen": "simulacion",
                "datos": datos,
            }), encoding="utf-8")
        return caso

    def test_diez_validos_solo_revision_humana(self):
        with tempfile.TemporaryDirectory() as tmp:
            caso = self.crear(tmp)
            resultado = revisar_caso(caso)
            self.assertEqual(resultado["estado"], "APTO_PARA_REVISION_HUMANA")
            self.assertFalse(resultado["aprobado_para_publicar"])
            reporte = revisar_buzon(tmp)
            self.assertEqual(reporte["casos_revisados"], 1)
            self.assertTrue((Path(tmp) / "hab11_control_calidad.json").exists())

    def test_falta_departamento(self):
        with tempfile.TemporaryDirectory() as tmp:
            caso = self.crear(tmp)
            (caso / "DEP-05.json").unlink()
            self.assertEqual(revisar_caso(caso)["estado"], "REQUIERE_CORRECCION")

    def test_impide_publicacion_automatica(self):
        with tempfile.TemporaryDirectory() as tmp:
            caso = self.crear(tmp)
            ruta = caso / "DEP-09.json"
            item = json.loads(ruta.read_text())
            item["datos"]["enviado"] = True
            ruta.write_text(json.dumps(item))
            self.assertEqual(revisar_caso(caso)["estado"], "REQUIERE_CORRECCION")

    def test_error_de_formato_no_interrumpe_el_lote(self):
        for dep, campo, valor in (
            ("DEP-00", "folio", []), ("DEP-01", "issue", {}),
            ("DEP-04", "datos", None), ("DEP-09", "datos", ["enviado"]),
        ):
            with self.subTest(dep=dep), tempfile.TemporaryDirectory() as tmp:
                caso = self.crear(tmp)
                otro = copytree(caso, Path(tmp) / "issue_13")
                for ficha in otro.glob("DEP-*.json"):
                    obj = json.loads(ficha.read_text(encoding="utf-8"))
                    obj.update(issue=13, folio="SYSD-SIM-20261209-003")
                    ficha.write_text(json.dumps(obj), encoding="utf-8")
                ruta = caso / (dep + ".json")
                obj = json.loads(ruta.read_text(encoding="utf-8"))
                obj[campo] = valor
                ruta.write_text(json.dumps(obj), encoding="utf-8")
                informe = revisar_buzon(tmp)["resultados"]
                self.assertEqual(informe["issue_12"]["estado"], "REQUIERE_CORRECCION")
                self.assertTrue(any(dep in mensaje for mensaje in informe["issue_12"]["errores"]))
                self.assertEqual(informe["issue_13"]["estado"], "APTO_PARA_REVISION_HUMANA")
                self.assertFalse(informe["issue_13"]["aprobado_para_publicar"])

    def test_identificadores_invalidos_aunque_coincidan(self):
        with tempfile.TemporaryDirectory() as tmp:
            caso = self.crear(tmp)
            for ruta in caso.glob("DEP-*.json"):
                obj = json.loads(ruta.read_text(encoding="utf-8"))
                obj.update(folio=" ", issue=True)
                ruta.write_text(json.dumps(obj), encoding="utf-8")
            errores = revisar_caso(caso)["errores"]
            self.assertTrue(any("folio" in e for e in errores))
            self.assertTrue(any("issue" in e for e in errores))


if __name__ == "__main__":
    unittest.main()
