# Pipeline DataOps de ventas - La Curacao (Grupo EFE)

> Trabajo academico del curso DataOps. Los datos son **simulados** con la estructura de un sistema de ventas retail, ya que no se tiene acceso a los sistemas de la empresa.

Pipeline en Jenkins que automatiza la consolidacion diaria de las ventas de smartphones
de 5 tiendas de Lima (El Agustino, SJL, Los Olivos, Ate y Callao) por canal tienda y
online, valida la calidad de los datos y publica un reporte de ventas.

## Problema
El Grupo EFE opera mas de 200 tiendas y vende por tienda fisica y online, con varias formas
de pago (alrededor del 40% de sus ventas se financia con Financiera Efectiva). Consolidar
a mano las exportaciones del POS de cada tienda toma horas, deja pasar errores (precios
vacios, duplicados, fechas mal escritas) y nadie se entera cuando algo falla.

## Etapas del pipeline
| Etapa | Script | Que hace |
|---|---|---|
| Checkout | - | Descarga el codigo desde GitHub |
| Verificar entorno | - | Comprueba que Python este disponible |
| Recibir datos de tiendas | `scripts/generar_datos.py` | Simula la exportacion diaria del POS de cada tienda |
| Extraer | `etl/extraer.py` | Consolida todos los CSV en uno solo |
| Transformar | `etl/transformar.py` | Limpia, rechaza registros con errores y calcula importes |
| Pruebas unitarias | `tests/` | Verifica las reglas de limpieza |
| Validar calidad | `etl/validar.py` | Puerta de calidad: si el rechazo supera el 10% el pipeline se detiene |
| Cargar y reportar | `etl/cargar.py` | Carga a un datamart SQLite y genera el reporte HTML |

## Ejecucion local (sin Jenkins)
```
python scripts\generar_datos.py --dias 30
python etl\extraer.py
python etl\transformar.py
python -m unittest discover -s tests -v
python etl\validar.py
python etl\cargar.py
```
No requiere librerias externas: solo Python 3.10 o superior.

## Salidas (en `output/`, archivadas por Jenkins)
- `reporte_ventas.html` - reporte con KPIs y tablas
- `reporte_ventas_por_tienda.csv`
- `registros_rechazados.csv` - registros descartados y su motivo
- `resumen_calidad.json`
- `datamart_ventas.db` - base SQLite con la tabla `fact_ventas`
