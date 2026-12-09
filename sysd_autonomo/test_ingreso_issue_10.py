"""Pruebas de aceptación de ingreso controlado del issue #10; sin red ni API."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingreso_issue_10 import ejecutar, validar_entrada, FOLIO


BASE = Path(__file__).resolve().parent
CASO = BASE / "entradas_aprobadas" / "issue_10.json"


class TestIngresoIssue10(unittest.TestCase):
    def test_diez_borradores_trazables(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = ejecutar(CASO, tmp)
            self.assertEqual(estado["total"], 10)
            self.assertEqual(estado["folio"], FOLIO)
            self.assertEqual(len(estado["departamentos"]), 10)
            for i in range(10):
                ficha = json.loads((Path(tmp) / f"DEP-{i:02d}.json").read_text(encoding="utf-8"))
                self.assertEqual(ficha["departamento"], f"DEP-{i:02d}")
                self.assertEqual(ficha["estado"], "BORRADOR_PENDIENTE_REVISION")
                self.assertEqual(ficha["aprobacion_humana"], "PENDIENTE")
                self.assertEqual(ficha["origen"].split("/")[-1], "10")
            android = json.loads((Path(tmp) / "DEP-01.json").read_text(encoding="utf-8"))
            self.assertFalse(android["evidencia"]["DIAGNOSTICO_CONFIRMADO"])
            recepcion = json.loads((Path(tmp) / "DEP-02.json").read_text(encoding="utf-8"))
            self.assertIsNone(recepcion["evidencia"]["precio_reparacion_mxn"])
            self.assertEqual(recepcion["evidencia"]["modelo"], "DESCONOCIDO")

    def test_repeticion_mismo_folio_no_duplica(self):
        with tempfile.TemporaryDirectory() as tmp:
            ejecutar(CASO, tmp)
            repetido = ejecutar(CASO, tmp)
            self.assertEqual(repetido["estado"], "SIN_CAMBIOS")
            self.assertEqual(len(list(Path(tmp).glob("DEP-*.json"))), 10)

    def test_rechazo_de_datos_adicionales_y_casos_distintos(self):
        ejemplo = json.loads(CASO.read_text(encoding="utf-8"))
        for cambio in ({"nombre_cliente": "PRIVADO"},
                       {"tipo_caso": "real"},
                       {"marca": "iPhone"},
                       {"pruebas_realizadas": ["carga probada"]},
                       {"aprobado_para_simulacion": False}):
            c = dict(ejemplo, **cambio)
            with self.assertRaises(ValueError):
                validar_entrada(c)

    def test_ficha_manipulada_se_bloquea(self):
        with tempfile.TemporaryDirectory() as tmp:
            ejecutar(CASO, tmp)
            (Path(tmp) / "DEP-02.json").write_text('{"alterado":true}', encoding="utf-8")
            with self.assertRaises(ValueError):
                ejecutar(CASO, tmp)


if __name__ == "__main__":
    unittest.main()
