import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones"))
from atender_buzon import atender, prompt_para
from motor_qwen import limpiar

class TestAtender(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        (self.base / "buzon" / "entradas").mkdir(parents=True)

    def guardar(self, id, para="datos"):
        obj = {"id": id, "de": "direccion", "para": para, "asunto": "Revisar código",
               "texto": "Comprobar la validación del buzón.", "fecha": "2026-12-05T09:40:00Z"}
        (self.base / "buzon" / "entradas" / (id + ".json")).write_text(json.dumps(obj))
        return obj

    def test_responder_omite_direccion_y_no_mueve_entradas(self):
        self.guardar("respuesta", "direccion")
        self.guardar("tarea")
        r = atender(self.base, motor=lambda p: (True, "Se revisó el texto y esta respuesta queda pendiente de revisión humana, sin afirmar que se haya ejecutado ningún código.", {}))
        self.assertEqual((r["respondidos"], r["fallos"], r["omitidos"]), (1, 0, 1))
        self.assertTrue((self.base / "buzon" / "entradas" / "tarea.json").exists())
        salida = json.loads((self.base / "salida_respuestas" / "re-tarea.json").read_text())
        self.assertEqual(salida["estado"], "PENDIENTE_REVISION_HUMANA")
        self.assertEqual(salida["para"], "direccion")

    def test_error_no_inventa_respuesta(self):
        self.guardar("tarea")
        r = atender(self.base, motor=lambda p: (False, "", {"motivo": "invalido"}))
        self.assertEqual(r["fallos"], 1)
        salida = json.loads((self.base / "salida_respuestas" / "re-tarea.json").read_text())
        self.assertNotIn("texto", salida)
        self.assertEqual(salida["estado"], "ERROR_QWEN")

    def test_filtra_id(self):
        self.guardar("a")
        self.guardar("b")
        r = atender(self.base, ids={"b"}, motor=lambda p: (True, "Texto de análisis verificado pendiente de revisión humana, esta prueba comprueba el filtrado de destinatarios.", {}))
        self.assertEqual(r["respondidos"], 1)
        self.assertTrue((self.base / "salida_respuestas" / "re-b.json").exists())
        self.assertFalse((self.base / "salida_respuestas" / "re-a.json").exists())

    def test_extraccion_qwen(self):
        prompt = "/no_think\nTarea\nFIN DEL MENSAJE"
        raw = "\nLoading model...\n> " + prompt + "\nLa respuesta corresponde al mensaje recibido y necesita revisión humana antes de su uso.\n\nExiting...\n"
        self.assertEqual(limpiar(raw, prompt), "La respuesta corresponde al mensaje recibido y necesita revisión humana antes de su uso.")

    def test_prompt_truncado(self):
        raw = "\nLoading model...\n> /no_think ... (truncated)\nLa validación comprobable se encuentra en el código real y requiere revisión.\n\nExiting...\n"
        self.assertEqual(limpiar(raw, "texto largo FIN DEL MENSAJE"), "La validación comprobable se encuentra en el código real y requiere revisión.")

    def test_no_lee_contexto_fuera_de_operaciones(self):
        obj = self.guardar("tarea")
        obj["archivo_contexto"] = "../../secreto"
        self.assertNotIn("CÓDIGO REAL", prompt_para(obj, self.base))

if __name__ == "__main__":
    unittest.main()
