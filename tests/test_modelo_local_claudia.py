"""Regresiones aisladas: no descargan Qwen ni ejecutan servicios de pago."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones"))
from modelo_local import auditar, extraer_respuesta, preparar_codigo, construir_prompt, primera_linea_stderr

RESPUESTA = ("En la función visible falta comprobar el tipo de entrada. "
             "Propongo una prueba con valor nulo y otro válido, registrando "
             "los resultados para revisión humana antes de modificar código.")


class TestModeloLocalClaudia(unittest.TestCase):
    def test_salida_directa(self):
        self.assertEqual(extraer_respuesta(RESPUESTA, "PROMPT"), (RESPUESTA, "ok"))

    def test_eco_completo(self):
        s = "cabecera\n> PROMPT" + RESPUESTA + "\nExiting..."
        self.assertEqual(extraer_respuesta(s, "PROMPT"), (RESPUESTA, "ok"))

    def test_eco_truncado(self):
        s = "Loading model\n> CODIGO: abc ... (truncated)\n" + RESPUESTA + "\nExiting..."
        self.assertEqual(extraer_respuesta(s, "PROMPT"), (RESPUESTA, "ok"))

    def test_rechaza_razonamiento_interno(self):
        s = "Loading model\n> PROMPT\n[Start thinking]\n" + RESPUESTA
        self.assertEqual(extraer_respuesta(s, "PROMPT")[1], "razonamiento_interno")

    def test_rechaza_banner_sin_eco_delimitable(self):
        s = "Loading model\n> CODIGO INCOMPLETO\n" + RESPUESTA
        self.assertEqual(extraer_respuesta(s, "PROMPT")[1], "eco_no_delimitable")

    def test_codigos_recortados_se_advierten(self):
        with tempfile.TemporaryDirectory() as t:
            ruta = Path(t) / "archivo.py"
            ruta.write_text("x = 1\n" * 1000)
            codigo, parcial = preparar_codigo(ruta)
            self.assertTrue(parcial)
            self.assertLessEqual(len(codigo), 2900)
            self.assertIn("CÓDIGO PARCIAL",
                          construir_prompt("datos", "archivo.py", codigo, parcial))

    def test_motor_falso_devuelve_uno_de_uno(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            (base / "sysd_autonomo").mkdir()
            (base / "sysd_autonomo" / "bus.py").write_text("def prueba():\n    return 42\n")
            cli = base / "llama_falso.py"
            cli.write_text("#!/usr/bin/env python3\nprint(" + repr(RESPUESTA) + ")\n")
            cli.chmod(0o755)
            informe = auditar(base, base / "salida", str(cli), "fake", solo="resumen")
            self.assertEqual((informe["validos"], informe["total"]), (1, 1))
            self.assertTrue((base / "salida" / "informe.json").is_file())

    def test_fuente_ausente_no_finge_respuesta(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            resultado = auditar(base, base / "salida", "/no/cli", "fake", solo="resumen")
            self.assertEqual(resultado["validos"], 0)
            self.assertEqual(resultado["resultados"][0]["motivo"], "fuente_ausente")

    def test_tiempos_en_salida_directa(self):
        s = RESPUESTA + "\n[ Prompt: 134.2 t/s | Generation: 33.7 t/s ]\nExiting..."
        self.assertEqual(extraer_respuesta(s, "PROMPT"), (RESPUESTA, "ok"))

    def test_tiempos_en_formato_conversacion(self):
        s = "Loading model\n> PROMPT" + RESPUESTA + "\n[ Prompt: 12.5 t/s | Generation: 8.9 t/s ]\nExiting..."
        self.assertEqual(extraer_respuesta(s, "PROMPT"), (RESPUESTA, "ok"))

    def test_cita_markdown_no_recorta(self):
        s = RESPUESTA + "\n> Una cita de prueba que debe permanecer en el texto."
        self.assertEqual(extraer_respuesta(s, "PROMPT"), (s, "ok"))

    def test_prefijo_ambiguo_no_se_aprueba(self):
        self.assertEqual(extraer_respuesta("> CODIGO\n" + RESPUESTA, "PROMPT")[1],
                         "eco_no_delimitable")

    def test_validacion_por_palabras(self):
        self.assertEqual(extraer_respuesta("palabra " * 19, "PROMPT")[1],
                         "palabras_fuera_de_rango")
        self.assertEqual(extraer_respuesta("palabra " * 111, "PROMPT")[1],
                         "palabras_fuera_de_rango")

    def test_stderr_breve_con_redaccion_de_secretos(self):
        self.assertEqual(primera_linea_stderr("\n error: opción inválida\nlínea posterior"),
                         "error: opción inválida")
        self.assertNotIn("ghp_", primera_linea_stderr("ghp_ABCD12345 opción no reconocida"))
        self.assertNotIn("correo@empresa.mx", primera_linea_stderr("correo@empresa.mx"))

    def test_error_cli_preserva_motivo_sin_ejecutar_modelo(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            (base / "sysd_autonomo").mkdir()
            (base / "sysd_autonomo" / "bus.py").write_text("x = 42")
            cli = base / "error_falso.py"
            cli.write_text("#!/usr/bin/env python3\nimport sys\nprint('error: bandera desconocida', file=sys.stderr)\nsys.exit(2)\n")
            cli.chmod(0o755)
            informe = auditar(base, base / "salida", str(cli), "fake", solo="resumen")
            res = informe["resultados"][0]
            self.assertEqual(res["estado"], "ERROR_EJECUCION")
            self.assertEqual(res["returncode"], 2)
            self.assertEqual(res["stderr_primera_linea"], "error: bandera desconocida")

    def test_rechaza_salida_que_reproduce_banner_historico(self):
        # Muestra reducida y recreada del patrón observado en el artefacto antiguo;
        # NO es un fixture íntegro de stdout real.
        s = "Loading model...\n▄▄ ▄▄\navailable commands:\n> CODIGO... (truncated)\n"
        s += "[Start thinking]\n" + RESPUESTA + "\n[ Prompt: 134.2 t/s | Generation: 33.7 t/s ]"
        self.assertNotEqual(extraer_respuesta(s, "PROMPT")[1], "ok")


if __name__ == "__main__":
    unittest.main()
