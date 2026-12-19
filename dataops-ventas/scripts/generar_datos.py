"""
Simula la exportacion diaria del sistema de ventas (POS) de cada tienda de
La Curacao (Grupo EFE) en Lima. Los datos son SIMULADOS con fines academicos.

Cada tienda deja un archivo CSV por dia en data/raw/. Como en la vida real,
una pequena parte de los registros llega con errores (precio vacio, cantidad
negativa, ventas duplicadas, fechas mal escritas, tiendas que no existen).

Uso:
    python scripts/generar_datos.py --dias 30 --tasa-error 0.03
    python scripts/generar_datos.py --dias 30 --tasa-error 0.25   (fuerza fallo)
"""
import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

# Codigo corto de cada tienda (simuladas) -> se usa en el id de la venta
TIENDAS = {"EL_AGUSTINO": "AGU", "SJL": "SJL", "LOS_OLIVOS": "OLI", "ATE": "ATE", "CALLAO": "CAL"}

PRODUCTOS = [
    ("P001", "Samsung", "Galaxy A16", 699.0),
    ("P002", "Samsung", "Galaxy A56", 1499.0),
    ("P003", "Samsung", "Galaxy S25", 3299.0),
    ("P004", "Apple", "iPhone 16", 3899.0),
    ("P005", "Apple", "iPhone 17 Pro", 5699.0),
    ("P006", "Xiaomi", "Redmi Note 14", 899.0),
    ("P007", "Xiaomi", "Poco X7", 1199.0),
    ("P008", "Motorola", "Moto G85", 849.0),
    ("P009", "Motorola", "Edge 60", 1599.0),
    ("P010", "Honor", "Magic 7 Lite", 1299.0),
    ("P011", "Oppo", "Reno 13", 1699.0),
    ("P012", "Vivo", "Y29", 649.0),
]

VENDEDORES = ["V01", "V02", "V03", "V04", "V05", "V06", "V07", "V08", "V09", "V10"]
# Segun el Grupo EFE, ~40% de sus ventas se financia con Financiera Efectiva
METODOS_PAGO = ["CREDITO_EFECTIVA", "TARJETA", "EFECTIVO", "YAPE_PLIN"]
PESOS_PAGO = [40, 30, 18, 12]
CANALES = ["TIENDA", "ONLINE"]
PESOS_CANAL = [75, 25]

COLUMNAS = ["id_venta", "fecha", "tienda", "id_producto", "marca", "modelo",
            "cantidad", "precio_unitario", "descuento_pct", "canal", "metodo_pago", "vendedor"]


def ensuciar(fila, rnd):
    """Introduce un error tipico de digitacion o de integracion."""
    tipo = rnd.choice(["precio_vacio", "cantidad_negativa", "fecha_mala",
                       "tienda_invalida", "producto_vacio"])
    if tipo == "precio_vacio":
        fila["precio_unitario"] = ""
    elif tipo == "cantidad_negativa":
        fila["cantidad"] = str(-abs(int(fila["cantidad"])))
    elif tipo == "fecha_mala":
        fila["fecha"] = fila["fecha"].replace("-", "/")[::-1]
    elif tipo == "tienda_invalida":
        fila["tienda"] = "TIENDA_X"
    elif tipo == "producto_vacio":
        fila["id_producto"] = ""
    return fila


def generar(dias, tasa_error, salida, fecha_fin, semilla):
    salida.mkdir(parents=True, exist_ok=True)
    for f in salida.glob("ventas_*.csv"):
        f.unlink()

    rnd = random.Random(semilla)
    total, sucios = 0, 0
    for d in range(dias):
        dia = fecha_fin - timedelta(days=dias - 1 - d)
        es_finde = dia.weekday() >= 5
        for tienda in TIENDAS:
            n = rnd.randint(25, 45) + (15 if es_finde else 0)
            filas = []
            for i in range(n):
                cod, marca, modelo, precio = rnd.choice(PRODUCTOS)
                fila = {
                    "id_venta": f"{TIENDAS[tienda]}-{dia:%Y%m%d}-{i + 1:04d}",
                    "fecha": dia.isoformat(),
                    "tienda": tienda,
                    "id_producto": cod,
                    "marca": marca,
                    "modelo": modelo,
                    "cantidad": str(rnd.choices([1, 2, 3], [85, 12, 3])[0]),
                    "precio_unitario": f"{precio:.2f}",
                    "descuento_pct": str(rnd.choice([0, 0, 0, 5, 10, 15])),
                    "canal": rnd.choices(CANALES, PESOS_CANAL)[0],
                    "metodo_pago": rnd.choices(METODOS_PAGO, PESOS_PAGO)[0],
                    "vendedor": rnd.choice(VENDEDORES),
                }
                if rnd.random() < tasa_error:
                    fila = ensuciar(fila, rnd)
                    sucios += 1
                filas.append(fila)

            # Duplicados: el POS a veces reenvia la misma venta
            if rnd.random() < tasa_error * 3:
                filas.append(dict(rnd.choice(filas)))
                sucios += 1

            archivo = salida / f"ventas_{tienda}_{dia:%Y%m%d}.csv"
            with open(archivo, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=COLUMNAS)
                w.writeheader()
                w.writerows(filas)
            total += len(filas)

    print(f"[GENERAR] Archivos creados en: {salida}")
    print(f"[GENERAR] Dias: {dias} | Tiendas: {len(TIENDAS)} | Registros: {total} "
          f"| Registros con error simulado: {sucios}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--dias", type=int, default=30)
    p.add_argument("--tasa-error", type=float, default=0.03)
    p.add_argument("--salida", default="data/raw")
    p.add_argument("--semilla", type=int, default=2026)
    a = p.parse_args()
    generar(a.dias, a.tasa_error, Path(a.salida), date.today(), a.semilla)
