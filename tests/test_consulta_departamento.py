import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones"))
from consulta_departamento import DEPARTAMENTOS, ejecutar, preparar


class ConsultaVentanilla(unittest.TestCase):
    def test_diez_roles(self):
        self.assertEqual(len(DEPARTAMENTOS), 10)
        self.assertTrue(all(isinstance(x, str) for x in DEPARTAMENTOS.values()))

    def test_rechaza_departamento_desconocido(self):
        with self.assertRaises(ValueError):
            preparar("fantasma", "Revisa una tarea técnica documentada.")

    def test_rechaza_peticiones_vacias_o_largas(self):
        with self.assertRaises(ValueError):
            preparar("android", "Hola")
        with self.assertRaises(ValueError):
            preparar("android", "a" * 1300)

    def test_consulta_real_no_simulada_en_registro(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            calls = []
            def motor(prompt):
                calls.append(prompt)
                return True, "La revisión debe comprobar la función que recibe mensajes y contrastar sus resultados con las pruebas del repositorio antes de publicarlos.", {"returncode": 0}
            registro = ejecutar("datos", "Revisa la validación del buzón y plantea una prueba.", p / "respuestas", motor, p / "resumen.md")
            self.assertEqual(len(calls), 1)
            self.assertIn("Elaboración de datos", calls[0])
            self.assertEqual(registro["estado"], "PENDIENTE_REVISION_HUMANA")
            self.assertTrue((p / "respuestas" / "respuesta.json").exists())
            self.assertIn("Respuesta de Qwen", (p / "resumen.md").read_text())

    def test_error_sin_falsa_respuesta(self):
        with tempfile.TemporaryDirectory() as folder:
            registro = ejecutar("iphone", "Revisa las pruebas seguras del iPhone.", folder,
                lambda prompt: (False, "", {"motivo": "sin_respuesta"}))
            self.assertEqual(registro["estado"], "ERROR_QWEN")
            self.assertIsNone(registro["respuesta"])


if __name__ == "__main__":
    unittest.main()
