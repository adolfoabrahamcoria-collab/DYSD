"""Verifica que la integración no dé escritura autónoma a main."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestPoliticaIntegracion(unittest.TestCase):
    def test_publicador_no_permite_main(self):
        script = ROOT / "operaciones/publicar_cambios.sh"
        p = subprocess.run(["bash", str(script), "estado", "main"],
                           capture_output=True, text=True, timeout=5, cwd=ROOT)
        self.assertEqual(p.returncode, 2)
        self.assertIn("Prohibido", p.stderr)

    def test_buzon_solo_escribe_en_rama_de_datos(self):
        entrada = (ROOT / ".github/workflows/sysd-entrada-movil.yml").read_text()
        responder = (ROOT / ".github/workflows/sysd-atender-buzon.yml").read_text()
        estado = (ROOT / ".github/workflows/sysd-estado.yml").read_text()
        for src in (entrada, responder, estado):
            self.assertNotIn("git push origin HEAD:main", src)
            self.assertNotIn("publicar_cambios.sh respuesta main", src)
        self.assertIn("publicar_cambios.sh respuesta sysd-datos", responder)
        self.assertIn("publicar_cambios.sh entrada sysd-datos", entrada)
        self.assertIn("publicar_cambios.sh estado sysd-datos", estado)

    def test_qwen_real_no_se_ejecuta_con_push(self):
        workflow = (ROOT / ".github/workflows/sysd-una-prueba-qwen.yml").read_text()
        self.assertIn("workflow_dispatch", workflow)
        self.assertNotIn("  push:", workflow)

    def test_estado_publico_sin_titulo_ni_texto(self):
        from sys import path
        path.insert(0, str(ROOT / "operaciones"))
        from estado_publico import generar_estado
        import tempfile
        import json
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            entries = root / "buzon/entradas"
            entries.mkdir(parents=True)
            (entries / "test-001.json").write_text(json.dumps({
                "id": "test-001", "de": "direccion", "para": "datos",
                "asunto": "ASUNTO_RESTRINGIDO", "texto": "TEXTO_RESTRINGIDO",
                "fecha": "2026-12-05T09:00:00Z",
                "autorizar_registro_publico": True,
                "datos_clientes": False
            }))
            res = json.dumps(generar_estado(root), ensure_ascii=False)
            self.assertNotIn("ASUNTO_RESTRINGIDO", res)
            self.assertNotIn("TEXTO_RESTRINGIDO", res)
            self.assertIn("test-001", res)


if __name__ == "__main__":
    unittest.main()
