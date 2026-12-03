import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree
from nube_unificada import BASE, IDS, ejecutar_lote, validar

class PruebasNube(unittest.TestCase):
    def setUp(self):
        self.ordenes=json.loads((BASE/"ordenes_nube.json").read_text(encoding="utf-8"))
    def test_diez_entregas(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); r=ejecutar_lote(self.ordenes,p)
            self.assertEqual(r["departamentos_cubiertos"],IDS)
            self.assertEqual(r["total"],10)
            for reg in r["registros"]:
                self.assertEqual(reg["estado"],"PENDIENTE_REVISION")
                self.assertGreaterEqual(len(reg["archivos"]),2)
                for a in reg["archivos"]:
                    self.assertEqual(hashlib.sha256((p/a["ruta"]).read_bytes()).hexdigest(),a["sha256"])
            self.assertEqual(ElementTree.parse(p/"NUBE-04-001/lona.svg").getroot().attrib["width"],"800mm")
            self.assertTrue((p/"NUBE-06-001/datos.csv").exists())
            self.assertIn("No energizar",(p/"NUBE-01-001/resultado.json").read_text())
            self.assertIn("No energizar",(p/"NUBE-03-001/resultado.json").read_text())
    def test_sin_autorizacion(self):
        t=copy.deepcopy(self.ordenes[0]);t["aprobada"]=False
        with tempfile.TemporaryDirectory() as d:
            r=ejecutar_lote([t],Path(d));self.assertEqual(r["registros"][0]["estado"],"NO_AUTORIZADA")
            self.assertEqual(r["registros"][0]["archivos"],[])
    def test_publicacion_bloqueada(self):
        with self.assertRaises(ValueError): validar(dict(self.ordenes[0],publicar=True))
    def test_datos_reales_bloqueados(self):
        with self.assertRaises(ValueError): validar(dict(self.ordenes[0],ficticia=False))
    def test_folio_invalido(self):
        with self.assertRaises(ValueError): validar(dict(self.ordenes[0],id="../x"))
    def test_duplicados(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): ejecutar_lote([self.ordenes[0]]*2,Path(d))
    def test_error_aislado(self):
        t=copy.deepcopy(self.ordenes);t[4]["entrada"]["ancho_cm"]=0
        with tempfile.TemporaryDirectory() as d:
            r=ejecutar_lote(t,Path(d));self.assertEqual(r["registros"][4]["estado"],"ERROR")
            self.assertEqual(len(r["departamentos_cubiertos"]),9)
if __name__=="__main__": unittest.main()
