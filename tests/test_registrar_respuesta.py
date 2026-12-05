import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "operaciones"))
from registrar_respuesta import registrar

def mensaje(autorizado=True):
    return {"id":"direccion-datos-ejemplo", "de":"direccion", "para":"datos",
            "asunto":"Auditar código", "texto":"Analiza un archivo interno sin datos privados.",
            "fecha":"2026-12-05T09:40:00Z",
            "autorizar_registro_publico":autorizado, "datos_clientes":False}
def respuesta():
    return {"id":"re-direccion-datos-ejemplo", "de":"datos", "para":"direccion",
            "responde_a":"direccion-datos-ejemplo", "asunto":"Re: Auditar código",
            "estado":"PENDIENTE_REVISION_HUMANA", "modelo":"Qwen3-0.6B-Q8_0",
            "texto":"El control de ID está presente en la función de validación. La comprobación debe ejecutarse con entradas válidas e inválidas, sin inventar resultados."}
class TestRegistro(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        (self.root/"buzon"/"entradas").mkdir(parents=True)
        (self.root/"salida_respuestas").mkdir()
    def crear(self, mensaje_obj=None, respuesta_obj=None):
        (self.root/"buzon"/"entradas"/"direccion-datos-ejemplo.json").write_text(json.dumps(mensaje_obj or mensaje()),encoding="utf-8")
        (self.root/"salida_respuestas"/"re-direccion-datos-ejemplo.json").write_text(json.dumps(respuesta_obj or respuesta()),encoding="utf-8")
    def test_registro_autorizado_e_idempotente(self):
        self.crear()
        self.assertEqual(len(registrar(self.root)),1)
        self.assertEqual(len(registrar(self.root)),0)
        guardado=json.loads((self.root/"buzon"/"respuestas"/"re-direccion-datos-ejemplo.json").read_text())
        self.assertEqual(guardado["estado"],"PENDIENTE_REVISION_HUMANA")
    def test_no_registra_si_no_autorizado(self):
        self.crear(mensaje(autorizado=False))
        self.assertEqual(len(registrar(self.root)),0)
        self.assertFalse((self.root/"buzon"/"respuestas"/"re-direccion-datos-ejemplo.json").exists())
    def test_no_registra_resultado_invalido(self):
        r=respuesta()
        r["estado"]="ERROR_QWEN"
        self.crear(respuesta_obj=r)
        self.assertEqual(len(registrar(self.root)),0)
    def test_no_registra_datos_cliente(self):
        m=mensaje()
        m["datos_clientes"]=True
        self.crear(mensaje_obj=m)
        self.assertEqual(len(registrar(self.root)),0)
if __name__=="__main__":
    unittest.main()
