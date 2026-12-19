"""Pruebas unitarias de las reglas de limpieza (se ejecutan en Jenkins)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etl.transformar import validar_fila  # noqa: E402

BASE = {
    "id_venta": "AGU-20261218-0001", "fecha": "2026-12-18", "tienda": "EL_AGUSTINO",
    "id_producto": "P001", "marca": "samsung", "modelo": "Galaxy A16",
    "cantidad": "2", "precio_unitario": "699.00", "descuento_pct": "10",
    "canal": "tienda", "metodo_pago": "credito_efectiva", "vendedor": "V01",
}


def fila(**cambios):
    f = dict(BASE)
    f.update(cambios)
    return f


class TestValidarFila(unittest.TestCase):
    def test_fila_valida_calcula_total(self):
        limpia, motivo = validar_fila(fila())
        self.assertIsNone(motivo)
        self.assertEqual(limpia["subtotal"], 1398.0)
        self.assertEqual(limpia["descuento"], 139.8)
        self.assertEqual(limpia["total"], 1258.2)

    def test_normaliza_textos(self):
        limpia, _ = validar_fila(fila())
        self.assertEqual(limpia["marca"], "Samsung")
        self.assertEqual(limpia["metodo_pago"], "CREDITO_EFECTIVA")
        self.assertEqual(limpia["canal"], "TIENDA")

    def test_rechaza_precio_vacio(self):
        self.assertEqual(validar_fila(fila(precio_unitario=""))[1], "precio_vacio")

    def test_rechaza_cantidad_negativa(self):
        self.assertEqual(validar_fila(fila(cantidad="-1"))[1], "cantidad_no_positiva")

    def test_rechaza_fecha_invalida(self):
        self.assertEqual(validar_fila(fila(fecha="81/21/6202"))[1], "fecha_invalida")

    def test_rechaza_tienda_desconocida(self):
        self.assertEqual(validar_fila(fila(tienda="TIENDA_X"))[1], "tienda_desconocida")

    def test_rechaza_producto_vacio(self):
        self.assertEqual(validar_fila(fila(id_producto=""))[1], "producto_vacio")


if __name__ == "__main__":
    unittest.main(verbosity=2)
