import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones"))
from buzon import estado_de, guardar, validar
from atender_buzon import atender, pendientes, prompt_para
from registrar_respuesta import registrar

class TestAuditoriaClaudia(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "buzon" / "entradas").mkdir(parents=True)

    def entrada(self, mid="tarea", texto="Auditar el buzón"):
        m = {"id": mid, "de": "direccion", "para": "datos", "asunto": "Auditoría",
             "texto": texto, "fecha": "2026-12-05T09:40:00Z",
             "autorizar_registro_publico": True, "datos_clientes": False}
        (self.root / "buzon" / "entradas" / (mid + ".json")).write_text(json.dumps(m))
        return m

    def test_prompt_ve_guardar_y_marca_truncamiento(self):
        obj = self.entrada()
        origen = Path(__file__).resolve().parents[1] / "operaciones" / "buzon.py"
        (self.root / "operaciones").mkdir()
        (self.root / "operaciones" / "buzon.py").write_text(origen.read_text())
        obj["archivo_contexto"] = "operaciones/buzon.py"
        obj["funciones"] = ["guardar", "huella"]
        p = prompt_para(obj, self.root)
        self.assertIn("def guardar", p)
        self.assertIn("def huella", p)
        obj["funciones"] = ["procesar", "validar", "estado_de", "guardar"]
        p = prompt_para(obj, self.root)
        self.assertIn("[CÓDIGO TRUNCADO:", p)

    def test_segunda_ejecucion_no_repite_respuesta(self):
        self.entrada()
        llamadas = []
        def motor(p):
            llamadas.append(p)
            return True, ("Se revisó código con evidencia, esta respuesta queda pendiente "
                          "de revisión humana sin afirmar pruebas inexistentes."), {}
        self.assertEqual(atender(self.root, motor=motor)["respondidos"], 1)
        self.assertEqual(atender(self.root, motor=motor)["respondidos"], 0)
        self.assertEqual(len(llamadas), 1)

    def test_dos_tareas_y_limite_uno(self):
        self.entrada("tarea-a")
        self.entrada("tarea-b")
        # Simular persistencia del primer resultado (en GitHub, la etapa registrar).
        r = atender(self.root, maximo=1, motor=lambda p: (True, "Análisis verificable pendiente de revisión humana de Dirección General.", {}))
        self.assertEqual(r["respondidos"], 1)
        self.assertEqual(sum(1 for _ in pendientes(self.root)), 2)
        registrar(self.root)
        self.assertEqual(estado_de(self.root, "tarea-a"), "RESPONDIDO")
        self.assertEqual(estado_de(self.root, "tarea-b"), "NUEVO")
        self.assertEqual(atender(self.root, maximo=1, motor=lambda p: (True, "Segunda tarea procesada y pendiente de revisión humana de Dirección General.", {}))["respondidos"], 1)

    def test_entrada_corrupta_no_bloquea_guardar(self):
        (self.root / "buzon" / "entradas" / "rota.json").write_text("{")
        m = {"id": "valida", "de": "direccion", "para": "datos", "asunto": "Prueba",
             "texto": "Analizar ejemplo", "fecha": "2026-12-05T09:40:00Z"}
        self.assertEqual(guardar(self.root, m)["estado"], "REGISTRADO")

    def test_privacidad_rechaza_correo_telefono_y_token(self):
        for contenido in ("cliente@correo.mx", "4433836347", "ghp_ABCDEFGHIJK123456"):
            with self.subTest(contenido=contenido):
                m = self.entrada("privado", contenido)
                with self.assertRaisesRegex(ValueError, "datos personales|credenciales"):
                    validar(m)

    def test_error_qwen_persiste_sin_texto_y_sin_diagnostico_crudo(self):
        m = self.entrada()
        atender(self.root, motor=lambda p: (False, "", {"secreto": "NO_PUBLICAR"}))
        nuevos = registrar(self.root)
        self.assertEqual(nuevos, ["buzon/errores/tarea.json"])
        archivo = self.root / "buzon" / "errores" / "tarea.json"
        contenido = archivo.read_text()
        self.assertNotIn("NO_PUBLICAR", contenido)
        self.assertNotIn("texto", json.loads(contenido))
        self.assertEqual(estado_de(self.root, "tarea"), "ERROR")
        self.assertEqual(sum(1 for _ in pendientes(self.root)), 0)

    def test_revision_requiere_decision_y_responsable(self):
        self.entrada()
        self.assertEqual(estado_de(self.root, "sin-entrada"), "INEXISTENTE")
        p = self.root / "buzon" / "revisiones" / "tarea.json"
        p.parent.mkdir()
        p.write_text("{}")
        self.assertEqual(estado_de(self.root, "tarea"), "NUEVO")
        p.write_text(json.dumps({"id": "tarea", "decision": "RECHAZADA", "por": "Direccion General"}))
        self.assertEqual(estado_de(self.root, "tarea"), "REVISADO")

if __name__ == "__main__":
    unittest.main()
