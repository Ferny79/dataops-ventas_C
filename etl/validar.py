"""ETAPA 3 - VALIDAR CALIDAD: puerta de calidad que detiene el pipeline si los datos no son confiables."""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etl.config import LIMPIO_FILE, MAX_TASA_RECHAZO, OUTPUT_DIR  # noqa: E402


def validar():
    with open(OUTPUT_DIR / "resumen_calidad.json", encoding="utf-8") as fh:
        resumen = json.load(fh)

    errores = []

    # Regla 1: tasa de rechazo aceptable
    if resumen["tasa_rechazo"] > MAX_TASA_RECHAZO:
        errores.append(f"Tasa de rechazo {resumen['tasa_rechazo']:.2%} supera el "
                       f"maximo permitido de {MAX_TASA_RECHAZO:.0%}")

    # Regla 2: debe haber datos validos
    if resumen["validos"] == 0:
        errores.append("No hay registros validos para cargar")
    else:
        with open(LIMPIO_FILE, encoding="utf-8") as fh:
            filas = list(csv.DictReader(fh))
        # Regla 3: sin ids duplicados
        ids = [f["id_venta"] for f in filas]
        if len(ids) != len(set(ids)):
            errores.append("Existen id_venta duplicados en los datos limpios")
        # Regla 4: importes positivos
        if any(float(f["total"]) <= 0 for f in filas):
            errores.append("Existen ventas con total menor o igual a cero")

    print("[VALIDAR] Reglas de calidad evaluadas: 4")
    if errores:
        for e in errores:
            print(f"[VALIDAR] FALLO: {e}")
        print("[VALIDAR] RESULTADO: datos NO aptos. Se detiene el pipeline.")
        sys.exit(1)
    print("[VALIDAR] RESULTADO: datos aptos para carga.")


if __name__ == "__main__":
    validar()
