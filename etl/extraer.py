"""ETAPA 1 - EXTRAER: consolida los CSV de todas las tiendas en un solo archivo."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etl.config import RAW_DIR, STAGING_DIR, STAGING_FILE  # noqa: E402


def extraer():
    archivos = sorted(RAW_DIR.glob("ventas_*.csv"))
    if not archivos:
        print("[EXTRAER] ERROR: no se encontraron archivos en data/raw")
        sys.exit(1)

    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    total = 0
    columnas = None
    with open(STAGING_FILE, "w", newline="", encoding="utf-8") as out:
        writer = None
        for archivo in archivos:
            with open(archivo, encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                if columnas is None:
                    columnas = reader.fieldnames + ["archivo_origen"]
                    writer = csv.DictWriter(out, fieldnames=columnas)
                    writer.writeheader()
                for fila in reader:
                    fila["archivo_origen"] = archivo.name
                    writer.writerow(fila)
                    total += 1

    print(f"[EXTRAER] Archivos leidos: {len(archivos)}")
    print(f"[EXTRAER] Registros consolidados: {total}")
    print(f"[EXTRAER] Salida: {STAGING_FILE}")


if __name__ == "__main__":
    extraer()
