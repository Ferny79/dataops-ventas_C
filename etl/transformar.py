"""ETAPA 2 - TRANSFORMAR: limpia, valida fila por fila y calcula importes."""
import csv
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etl.config import (  # noqa: E402
    LIMPIO_FILE, OUTPUT_DIR, RECHAZADOS_FILE, STAGING_FILE, TIENDAS_VALIDAS,
)


def validar_fila(fila):
    """Devuelve (fila_limpia, None) si es valida o (None, motivo) si se rechaza."""
    try:
        fecha = date.fromisoformat(fila["fecha"])
    except (ValueError, TypeError):
        return None, "fecha_invalida"
    if fila["tienda"] not in TIENDAS_VALIDAS:
        return None, "tienda_desconocida"
    if not fila["id_producto"]:
        return None, "producto_vacio"
    try:
        precio = float(fila["precio_unitario"])
    except (ValueError, TypeError):
        return None, "precio_vacio"
    try:
        cantidad = int(fila["cantidad"])
    except (ValueError, TypeError):
        return None, "cantidad_invalida"
    if cantidad <= 0:
        return None, "cantidad_no_positiva"
    if precio <= 0:
        return None, "precio_no_positivo"

    descuento = float(fila.get("descuento_pct") or 0)
    subtotal = round(precio * cantidad, 2)
    importe_descuento = round(subtotal * descuento / 100, 2)
    total = round(subtotal - importe_descuento, 2)

    limpia = {
        "id_venta": fila["id_venta"].strip(),
        "fecha": fecha.isoformat(),
        "anio_mes": fecha.strftime("%Y-%m"),
        "dia_semana": fecha.isoweekday(),
        "tienda": fila["tienda"],
        "id_producto": fila["id_producto"],
        "marca": fila["marca"].strip().title(),
        "modelo": fila["modelo"].strip(),
        "cantidad": cantidad,
        "precio_unitario": precio,
        "descuento_pct": descuento,
        "subtotal": subtotal,
        "descuento": importe_descuento,
        "total": total,
        "canal": fila["canal"].upper(),
        "metodo_pago": fila["metodo_pago"].upper(),
        "vendedor": fila["vendedor"],
    }
    return limpia, None


def transformar(origen=STAGING_FILE):
    with open(origen, encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))

    limpias, rechazadas, vistos = [], [], set()
    motivos = {}
    for fila in filas:
        limpia, motivo = validar_fila(fila)
        if limpia and limpia["id_venta"] in vistos:
            limpia, motivo = None, "duplicado"
        if limpia:
            vistos.add(limpia["id_venta"])
            limpias.append(limpia)
        else:
            fila["motivo_rechazo"] = motivo
            rechazadas.append(fila)
            motivos[motivo] = motivos.get(motivo, 0) + 1

    LIMPIO_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if limpias:
        with open(LIMPIO_FILE, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(limpias[0].keys()))
            w.writeheader()
            w.writerows(limpias)
    with open(RECHAZADOS_FILE, "w", newline="", encoding="utf-8") as fh:
        campos = list(filas[0].keys()) + ["motivo_rechazo"] if filas else ["motivo_rechazo"]
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows(rechazadas)

    resumen = {
        "leidos": len(filas),
        "validos": len(limpias),
        "rechazados": len(rechazadas),
        "tasa_rechazo": round(len(rechazadas) / len(filas), 4) if filas else 0,
        "motivos": motivos,
    }
    with open(OUTPUT_DIR / "resumen_calidad.json", "w", encoding="utf-8") as fh:
        json.dump(resumen, fh, indent=2)

    print(f"[TRANSFORMAR] Leidos: {resumen['leidos']} | Validos: {resumen['validos']} "
          f"| Rechazados: {resumen['rechazados']} ({resumen['tasa_rechazo']:.2%})")
    for m, n in sorted(motivos.items(), key=lambda x: -x[1]):
        print(f"[TRANSFORMAR]   - {m}: {n}")
    return resumen


if __name__ == "__main__":
    transformar()
