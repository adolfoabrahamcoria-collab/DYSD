import unittest
from xml.etree import ElementTree
from diseno_nube import render, validar
from caso_coordinado import validar as validar_caso, CAMPOS

ORDEN={"id":"DIS-001","departamento":"DEP-04","tipo":"lona","aprobada_produccion":True,
       "publicar":False,"ancho_cm":80,"alto_cm":40}
class Pruebas(unittest.TestCase):
    def test_horizontal(self):
        x=ElementTree.fromstring(render(ORDEN))
        self.assertEqual(x.attrib["width"],"800mm")
        self.assertEqual(x.attrib["height"],"400mm")
    def test_vertical(self):
        x=ElementTree.fromstring(render(dict(ORDEN,ancho_cm=40,alto_cm=80)))
        self.assertEqual(x.attrib["height"],"800mm")
    def test_xml_escape(self):
        self.assertIn("&amp;",render(dict(ORDEN,contacto="A & B")))
    def test_no_publicar(self):
        with self.assertRaises(ValueError): validar(dict(ORDEN,publicar=True))
    def test_no_autorizada(self):
        with self.assertRaises(ValueError): validar(dict(ORDEN,aprobada_produccion=False))
    def test_dimensiones(self):
        with self.assertRaises(ValueError): validar(dict(ORDEN,ancho_cm=0))
    def test_caso_asignacion(self):
        r=validar_caso(dict({c:"Borrador" for c in CAMPOS},departamentos=["DEP-03"]))
        self.assertEqual(r["departamentos"],["DEP-00","DEP-01","DEP-02","DEP-08"])
    def test_caso_incompleto(self):
        with self.assertRaises(ValueError): validar_caso({})
if __name__=="__main__": unittest.main()
