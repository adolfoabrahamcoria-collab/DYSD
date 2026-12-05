import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones"))
from estado_publico import generar_estado, escribir_estado
from entrada_movil import crear_entrada
from buzon import estado_de


class TestIntercambioPublico(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root = Path(self.t.name)

    def test_sin_entradas(self):
        estado = generar_estado(self.root)
        self.assertEqual(estado["total"], 0)
        self.assertEqual(estado["conteos"]["NUEVO"], 0)
        self.assertEqual(estado["mensajes"], [])

    def test_entrada_rechaza_si_no_confirma_publico(self):
        with self.assertRaisesRegex(ValueError, "confirmar"):
            crear_entrada(self.root, "datos", "Prueba", "Contenido interno", False)
        self.assertFalse((self.root / "buzon" / "entradas").exists())

    def test_confirmacion_cli_rechaza_false_sin_crear_entrada(self):
        cli = Path(__file__).resolve().parents[1] / "operaciones" / "entrada_movil.py"
        for confirmacion in ("false", "False", "", "TRUE"):
            with self.subTest(confirmacion=confirmacion):
                env = os.environ.copy()
                env.update({"DEPARTAMENTO": "datos", "ASUNTO": "Prueba",
                            "MENSAJE": "Mensaje de prueba sin datos reales",
                            "CONFIRMADO": confirmacion})
                proceso = subprocess.run([sys.executable, str(cli)],
                                         cwd=self.root, env=env, capture_output=True,
                                         text=True, timeout=10)
                self.assertNotEqual(proceso.returncode, 0)
                self.assertNotIn("Mensaje de prueba", proceso.stderr)

    def test_publicador_bash_sintaxis_y_reintentos(self):
        script = Path(__file__).resolve().parents[1] / "operaciones" / "publicar_cambios.sh"
        p = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        codigo = script.read_text()
        self.assertIn("for INTENTO in 1 2 3 4", codigo)
        self.assertIn('rev-parse FETCH_HEAD', codigo)
        self.assertIn('reset --hard', codigo)
        self.assertIn('/operaciones/estado_publico.py', codigo)
        self.assertIn('[[ "$BRANCH" == "sysd-datos" ]]', codigo)

    def test_rechaza_privacidad_antes_del_commit(self):
        for texto in ["contacto@empresa.mx", "5512345678", "ghp_TOKEN_DE_PRUEBA"]:
            with self.subTest(texto=texto):
                with self.assertRaisesRegex(ValueError, "datos personales|credenciales"):
                    crear_entrada(self.root, "datos", "Prueba", texto, True)

    def test_rechaza_entrada_larga_y_departamento_prohibido(self):
        with self.assertRaises(ValueError):
            crear_entrada(self.root, "direccion", "Prueba", "Texto válido", True)
        with self.assertRaises(ValueError):
            crear_entrada(self.root, "datos", "Prueba", "X" * 1301, True)

    def test_estados_persistidos_no_afirman_revisado_sin_aprobacion(self):
        resultado = crear_entrada(self.root, "datos", "Auditoría",
                                   "Revisar código de prueba ficticio", True)
        mid = resultado["id"]
        estado = generar_estado(self.root)
        self.assertEqual(estado["mensajes"][0]["estado"], "NUEVO")
        self.assertEqual(estado["conteos"]["NUEVO"], 1)
        ruta = self.root / "buzon" / "respuestas" / ("re-" + mid + ".json")
        ruta.parent.mkdir(parents=True)
        ruta.write_text("{}")
        self.assertEqual(estado_de(self.root, mid), "RESPONDIDO")
        self.assertEqual(generar_estado(self.root)["conteos"]["RESPONDIDO"], 1)
        revision = self.root / "buzon" / "revisiones" / (mid + ".json")
        revision.parent.mkdir(parents=True)
        revision.write_text("{}")
        self.assertEqual(estado_de(self.root, mid), "RESPONDIDO")
        revision.write_text(json.dumps({"id": mid, "por": "Direccion General",
                                        "decision": "RECHAZADA"}))
        self.assertEqual(generar_estado(self.root)["conteos"]["REVISADO"], 1)

    def test_corrupto_igual_a_invalido_y_estado_es_estable(self):
        carpeta = self.root / "buzon" / "entradas"
        carpeta.mkdir(parents=True)
        (carpeta / "rota.json").write_text("{")
        a = escribir_estado(self.root)
        self.assertEqual(a["conteos"]["INVALIDO"], 1)
        contenido = (self.root / "coordinacion" / "estado.json").read_text()
        b = escribir_estado(self.root)
        self.assertEqual(contenido, (self.root / "coordinacion" / "estado.json").read_text())
        self.assertEqual(a, b)

if __name__ == "__main__":
    unittest.main()
