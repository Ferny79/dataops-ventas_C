"""Configuracion comun del pipeline ETL - La Curacao (Grupo EFE), datos simulados."""
EMPRESA = "La Curacao (Grupo EFE)"
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

RAW_DIR = BASE / "data" / "raw"
STAGING_DIR = BASE / "data" / "staging"
OUTPUT_DIR = BASE / "output"
DB_PATH = BASE / "output" / "datamart_ventas.db"

STAGING_FILE = STAGING_DIR / "ventas_consolidadas.csv"
LIMPIO_FILE = STAGING_DIR / "ventas_limpias.csv"
RECHAZADOS_FILE = OUTPUT_DIR / "registros_rechazados.csv"

TIENDAS_VALIDAS = {"EL_AGUSTINO", "SJL", "LOS_OLIVOS", "ATE", "CALLAO"}

# Puerta de calidad: si se rechaza mas de este porcentaje, el pipeline falla
MAX_TASA_RECHAZO = 0.10
