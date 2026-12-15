"""Pruebas de HAB-11 sin acceso a red ni datos reales."""
import json
import tempfile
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


if __name__ == "__main__":
    unittest.main()
