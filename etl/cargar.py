"""ETAPA 4 - CARGAR: carga los datos limpios a un datamart SQLite y genera el reporte."""
import csv
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etl.config import DB_PATH, EMPRESA, LIMPIO_FILE, OUTPUT_DIR  # noqa: E402

DDL = """
CREATE TABLE fact_ventas (
    id_venta TEXT PRIMARY KEY,
    fecha TEXT, anio_mes TEXT, dia_semana INTEGER,
    tienda TEXT, id_producto TEXT, marca TEXT, modelo TEXT,
    cantidad INTEGER, precio_unitario REAL, descuento_pct REAL,
    subtotal REAL, descuento REAL, total REAL,
    canal TEXT, metodo_pago TEXT, vendedor TEXT
);
"""


def cargar():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    con = sqlite3.connect(DB_PATH)
    con.executescript(DDL)

    with open(LIMPIO_FILE, encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    cols = list(filas[0].keys())
    con.executemany(
        f"INSERT INTO fact_ventas ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
        [tuple(f[c] for c in cols) for f in filas],
    )
    con.commit()
    print(f"[CARGAR] Registros cargados en fact_ventas: {len(filas)}")
    print(f"[CARGAR] Base de datos: {DB_PATH}")

    generar_reportes(con)
    con.close()


def consulta(con, sql):
    cur = con.execute(sql)
    return [d[0] for d in cur.description], cur.fetchall()


def tabla_html(titulo, cab, filas):
    th = "".join(f"<th>{c}</th>" for c in cab)
    trs = "".join(
        "<tr>" + "".join(
            f"<td>{v:,.2f}</td>" if isinstance(v, float) else f"<td>{v}</td>" for v in f
        ) + "</tr>"
        for f in filas
    )
    return f"<h2>{titulo}</h2><table><tr>{th}</tr>{trs}</table>"


def generar_reportes(con):
    consultas = {
        "Ventas por tienda": """
            SELECT tienda, COUNT(*) AS transacciones, SUM(cantidad) AS unidades,
                   ROUND(SUM(total), 2) AS venta_total_soles
            FROM fact_ventas GROUP BY tienda ORDER BY venta_total_soles DESC""",
        "Top 5 modelos": """
            SELECT marca, modelo, SUM(cantidad) AS unidades,
                   ROUND(SUM(total), 2) AS venta_total_soles
            FROM fact_ventas GROUP BY marca, modelo
            ORDER BY venta_total_soles DESC LIMIT 5""",
        "Ventas por metodo de pago": """
            SELECT metodo_pago, COUNT(*) AS transacciones,
                   ROUND(SUM(total), 2) AS venta_total_soles
            FROM fact_ventas GROUP BY metodo_pago ORDER BY venta_total_soles DESC""",
        "Ventas por canal (omnicanalidad)": """
            SELECT canal, COUNT(*) AS transacciones,
                   ROUND(SUM(total), 2) AS venta_total_soles
            FROM fact_ventas GROUP BY canal ORDER BY venta_total_soles DESC""",
        "Ultimos 7 dias": """
            SELECT fecha, COUNT(*) AS transacciones, ROUND(SUM(total), 2) AS venta_total_soles
            FROM fact_ventas GROUP BY fecha ORDER BY fecha DESC LIMIT 7""",
    }

    _, [(n, venta)] = consulta(con, "SELECT COUNT(*), ROUND(SUM(total),2) FROM fact_ventas")
    secciones = []
    for titulo, sql in consultas.items():
        cab, filas = consulta(con, sql)
        secciones.append(tabla_html(titulo, cab, filas))
        if titulo == "Ventas por tienda":
            with open(OUTPUT_DIR / "reporte_ventas_por_tienda.csv", "w",
                      newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(cab)
                w.writerows(filas)

    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Reporte de ventas - {EMPRESA}</title>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;margin:32px;color:#222}}
h1{{margin-bottom:4px}} .sub{{color:#666;margin-top:0}}
.kpi{{display:inline-block;background:#f2f5f9;border-radius:8px;padding:12px 20px;margin:8px 12px 8px 0}}
.kpi b{{display:block;font-size:22px}}
table{{border-collapse:collapse;margin-bottom:24px;min-width:480px}}
th,td{{border:1px solid #ddd;padding:6px 10px;text-align:left}} th{{background:#1f4e79;color:#fff}}
</style></head><body>
<h1>{EMPRESA} - Reporte automatico de ventas de smartphones</h1>
<p class="sub">Generado por el pipeline de Jenkins el {datetime.now():%d/%m/%Y %H:%M} &middot; Datos simulados con fines academicos</p>
<div class="kpi">Transacciones<b>{n:,}</b></div>
<div class="kpi">Venta total (S/)<b>{venta:,.2f}</b></div>
{''.join(secciones)}
</body></html>"""
    with open(OUTPUT_DIR / "reporte_ventas.html", "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"[CARGAR] Venta total: S/ {venta:,.2f} en {n} transacciones")
    print("[CARGAR] Reportes generados: reporte_ventas.html, reporte_ventas_por_tienda.csv")


if __name__ == "__main__":
    cargar()
