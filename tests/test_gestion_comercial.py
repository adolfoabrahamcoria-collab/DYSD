import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones" / "comercial"))
from gestion import validar, generar

DATA = Path(__file__).resolve().parents[1] / "operaciones" / "comercial" / "prospectos.json"

class TestGestionComercial(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(DATA.read_text(encoding="utf-8"))

    def test_base_valida_y_seis_sin_contacto(self):
        ps = validar(self.data)["prospectos"]
        self.assertEqual(len(ps), 6)
        self.assertEqual(sum(x["fuente_primaria_verificada"] for x in ps), 2)
        self.assertTrue(all(p["estado"] == "IDENTIFICADO" for p in ps))

    def test_duplicate_bloqueado(self):
        d = deepcopy(self.data)
        d["prospectos"].append(deepcopy(d["prospectos"][0]))
        with self.assertRaisesRegex(ValueError, "duplicado"):
            validar(d)

    def test_venta_sin_evidencia_bloqueada(self):
        d = deepcopy(self.data)
        d["prospectos"][0]["estado"] = "VENTA"
        with self.assertRaisesRegex(ValueError, "No publicar"):
            validar(d)

    def test_fuente_insegura_bloqueada(self):
        d = deepcopy(self.data)
        d["prospectos"][0]["fuente_url"] = "http://localhost/"
        with self.assertRaisesRegex(ValueError, "Fuente"):
            validar(d)

    def test_no_inventa_resultados(self):
        reporte = generar(self.data)
        self.assertIn("Contactos efectuados en esta mision: 0", reporte)
        self.assertIn("ventas: 0", reporte)
        self.assertIn("NO ENVIADO", reporte)
        self.assertIn("Hotel Don Julio", reporte)

if __name__ == "__main__":
    unittest.main()
