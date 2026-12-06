"""Pruebas sin red y sin claves de API para las diez tareas ficticias."""
import unittest

from departamentos_ia import cargar_tareas, validar_respuestas, respaldo_reglas


class TestDiezDepartamentosIA(unittest.TestCase):
    def setUp(self):
        self.tareas = cargar_tareas()
        self.correctos = [
            {"id": t["id"], "departamento": t["departamento"], "borrador": "Borrador para revisión."}
            for t in self.tareas
        ]

    def test_acepta_diez_pares_aunque_cambie_el_orden(self):
        items = validar_respuestas(self.tareas, {"resultados": list(reversed(self.correctos))})
        self.assertEqual(len(items), 10)
        self.assertEqual(items[0]["id"], self.tareas[0]["id"])
        self.assertTrue(all(i["estado"] == "PENDIENTE_REVISION" for i in items))

    def test_rechaza_id_inventado(self):
        items = [dict(x) for x in self.correctos]
        items[0]["id"] = "inventado"
        with self.assertRaises(ValueError):
            validar_respuestas(self.tareas, {"resultados": items})

    def test_rechaza_departamento_intercambiado(self):
        items = [dict(x) for x in self.correctos]
        items[0]["departamento"] = "DEP-09"
        with self.assertRaises(ValueError):
            validar_respuestas(self.tareas, {"resultados": items})

    def test_rechaza_duplicados_y_faltantes(self):
        with self.assertRaises(ValueError):
            validar_respuestas(self.tareas, {"resultados": self.correctos[:-1]})
        with self.assertRaises(ValueError):
            validar_respuestas(self.tareas, {"resultados": self.correctos[:-1] + [self.correctos[0]]})

    def test_rechaza_borrador_vacio_o_demasiado_largo(self):
        items = [dict(x) for x in self.correctos]
        items[0]["borrador"] = " "
        with self.assertRaises(ValueError):
            validar_respuestas(self.tareas, {"resultados": items})
        items[0]["borrador"] = "palabra " * 81
        with self.assertRaises(ValueError):
            validar_respuestas(self.tareas, {"resultados": items})

    def test_respaldo_es_reglas_no_ia(self):
        items = respaldo_reglas(self.tareas)
        self.assertEqual(len(items), 10)
        self.assertEqual({x["departamento"] for x in items},
                         {f"DEP-{i:02d}" for i in range(10)})
        self.assertTrue(all(x["motor"] == "reglas Python, sin IA" for x in items))
        self.assertTrue(all(x["estado"] == "BORRADOR_REGLAS_PENDIENTE_REVISION" for x in items))


if __name__ == "__main__":
    unittest.main()
