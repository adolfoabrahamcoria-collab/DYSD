import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones"))
from buzon import DEPTOS, guardar, procesar


def mensaje(ident="direccion-android-001", **kwargs):
    m = {"id": ident, "de": "direccion", "para": "android",
         "asunto": "Revisar flujo", "texto": "Revisar código Android sin datos de clientes.",
         "fecha": "2026-12-05T09:32:00Z"}
    m.update(kwargs)
    return m


class TestBuzon(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_diez_departamentos(self):
        self.assertEqual(len(DEPTOS), 10)

    def test_guarda_y_deduplica(self):
        self.assertEqual(guardar(self.root, mensaje())["estado"], "REGISTRADO")
        self.assertEqual(guardar(self.root, mensaje("otro-id", fecha="2026-12-05T10:00:00Z"))["estado"], "DUPLICADO")
        self.assertEqual(len(list((self.root / "buzon" / "entradas").glob("*.json"))), 1)

    def test_id_conflictivo(self):
        guardar(self.root, mensaje())
        with self.assertRaisesRegex(ValueError, "Conflicto"):
            guardar(self.root, mensaje(texto="Texto cambiado"))

    def test_ruta_y_departamento_prohibidos(self):
        with self.assertRaises(ValueError):
            guardar(self.root, mensaje("../escapar"))
        with self.assertRaises(ValueError):
            guardar(self.root, mensaje(para="desconocido"))

    def test_enruta_sin_fingir_trabajo(self):
        guardar(self.root, mensaje())
        r = procesar(self.root)
        self.assertEqual((r["enrutados"], r["errores"]), (1, 0))
        item = json.loads((self.root / "salida_buzon" / "direccion-android-001.json").read_text())
        self.assertEqual(item["estado"], "PENDIENTE_TRABAJO")
        self.assertNotIn("respuesta", item)
        self.assertEqual(procesar(self.root)["resultados"], r["resultados"])

    def test_duplicados_entre_archivos(self):
        ruta = self.root / "buzon" / "entradas"
        ruta.mkdir(parents=True)
        (ruta / "a.json").write_text(json.dumps(mensaje("a")))
        (ruta / "b.json").write_text(json.dumps(mensaje("b")))
        self.assertEqual(procesar(self.root)["duplicados"], 1)

    def test_archivo_corrupto(self):
        ruta = self.root / "buzon" / "entradas"
        ruta.mkdir(parents=True)
        (ruta / "malo.json").write_text("{mal")
        self.assertEqual(procesar(self.root)["errores"], 1)


if __name__ == "__main__":
    unittest.main()
