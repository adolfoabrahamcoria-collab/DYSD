"""Regresiones de CLA-013: el fallo de diseño no bloquea los otros departamentos."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones"))
import cartera_departamental as cartera


class TestCarteraCLA013(unittest.TestCase):
    def test_svg_malformado_conserva_estado_y_nueve_entregas(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(cartera, "lona", return_value="<svg>"):
                informe = cartera.procesar(Path(tmp))
            self.assertEqual(informe["entregables_validos"], 9)
            self.assertEqual(informe["departamentos"][4]["estado"], "ERROR")
            self.assertEqual(json.loads((Path(tmp)/"estado.json").read_text()), informe)
            self.assertTrue((Path(tmp)/"agenda.md").is_file())
            self.assertFalse((Path(tmp)/"lona.svg").exists())

    def test_servicio_en_desc_no_sustituye_rotulo(self):
        svg = cartera.lona().replace(">Informática</text>", ">Otro</text>")
        svg = svg.replace("</desc>", " Informática</desc>")
        with self.assertRaises(ValueError):
            cartera.validar("DEP-04", svg)

    def test_resumen_de_24_palabras(self):
        salida = cartera.entregar("DEP-05")
        cuerpo = salida.rsplit("\n\n", 1)[-1].strip()
        self.assertEqual(len(cuerpo.split()), 24)
        for servicio in cartera.SERVICIOS:
            self.assertIn(servicio.lower(), cuerpo)
        cartera.validar("DEP-05", salida)

    def test_resumen_rechaza_longitud_incorrecta(self):
        for cantidad in (19, 26):
            contenido = cartera.texto("Resumen institucional", " ".join(["texto"] * cantidad))
            with self.subTest(cantidad=cantidad):
                with self.assertRaisesRegex(ValueError, "rango"):
                    cartera.validar("DEP-05", contenido)

    def test_lona_normal(self):
        cartera.validar("DEP-04", cartera.lona())

    def test_duplicado_rechazado(self):
        svg = cartera.lona().replace("</g>", "<text>Informática</text></g>")
        with self.assertRaises(ValueError):
            cartera.validar("DEP-04", svg)


if __name__ == "__main__":
    unittest.main()
