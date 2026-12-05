"""Prueba de conflicto real entre dos escritores usando Git local, sin red."""
import json
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path


def cmd(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True)


class TestReintentosGit(unittest.TestCase):
    def test_push_en_conflicto_recupera_estado_actualizado(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            remoto = raiz / "remoto.git"
            a = raiz / "worker"
            b = raiz / "otro"
            cmd("git", "init", "--bare", str(remoto))
            cmd("git", "clone", str(remoto), str(a))
            cmd("git", "switch", "-c", "main", cwd=a)
            for clave, valor in (("user.name", "SYSD test"),
                                 ("user.email", "sysd-test@example.invalid")):
                cmd("git", "config", clave, valor, cwd=a)
            (a / "operaciones").mkdir()
            (a / "buzon" / "entradas").mkdir(parents=True)
            (a / "buzon" / "entradas" / "uno.json").write_text("{}")
            codigo_estado = (
                "import json\n"
                "from pathlib import Path\n"
                "import sys\n"
                "root = Path(sys.argv[sys.argv.index('--root') + 1])\n"
                "b = root / 'buzon/entradas'\n"
                "p = root / 'coordinacion/estado.json'\n"
                "p.parent.mkdir(exist_ok=True)\n"
                "p.write_text(json.dumps({'total': len(list(b.glob('*.json')))}))\n"
            )
            (a / "operaciones" / "estado_publico.py").write_text(codigo_estado)
            original = (Path(__file__).resolve().parents[1]
                        / "operaciones" / "publicar_cambios.sh")
            (a / "operaciones" / "publicar_cambios.sh").write_text(
                original.read_text(encoding="utf-8"), encoding="utf-8")
            cmd("git", "add", ".", cwd=a)
            cmd("git", "commit", "-m", "base", cwd=a)
            cmd("git", "push", "-u", "origin", "main", cwd=a)
            cmd("git", "push", "origin", "main:sysd-datos", cwd=a)
            cmd("git", "clone", "-b", "sysd-datos", str(remoto), str(b))
            for clave, valor in (("user.name", "SYSD test"),
                                 ("user.email", "sysd-test@example.invalid")):
                cmd("git", "config", clave, valor, cwd=b)

            hook = a / ".git" / "hooks" / "pre-push"
            testigo = raiz / "publicado.txt"
            hook.write_text(
                "#!/bin/sh\n"
                "set -e\n"
                "unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR\n"
                "if [ ! -e " + shlex.quote(str(testigo)) + " ]; then\n"
                " touch " + shlex.quote(str(testigo)) + "\n"
                " echo '{}' > " + shlex.quote(str(b / "buzon/entradas/dos.json")) + "\n"
                " git -C " + shlex.quote(str(b)) + " add .\n"
                " git -C " + shlex.quote(str(b)) + " commit -m 'otra tarea'\n"
                " git -C " + shlex.quote(str(b)) + " push origin sysd-datos\n"
                "fi\n"
            )
            hook.chmod(0o755)

            proceso = subprocess.run(
                ["bash", "operaciones/publicar_cambios.sh", "estado", "sysd-datos"],
                cwd=a, capture_output=True, text=True, timeout=30
            )
            self.assertEqual(proceso.returncode, 0,
                             proceso.stdout + "\n" + proceso.stderr)
            self.assertTrue(testigo.exists())
            cmd("git", "pull", "--ff-only", "origin", "sysd-datos", cwd=b)
            estado = json.loads((b / "coordinacion" / "estado.json").read_text())
            self.assertEqual(estado["total"], 2, proceso.stdout + "\n" + proceso.stderr)
            self.assertIn("Conflicto de publicación", proceso.stderr)


if __name__ == "__main__":
    unittest.main()
