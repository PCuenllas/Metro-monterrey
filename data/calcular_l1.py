"""Recalcula distancia_m y tiempo_s de los tramos de la L1 a partir de las coordenadas.

Si se cambia alguna lat/lon de la L1 en estaciones.json, basta con volver a ejecutar:
    python data/calcular_l1.py

- distancia: línea recta (haversine) x K. K se saca para que la L1 sume
  18.828 m, que es su longitud oficial (Wikipedia, "Metrorrey Line 1").
- tiempo: el mismo ajuste que salió con los tramos de L2/L3:
  tiempo_s = 21.5 + distancia_m / 11.47
"""

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from core.heuristica import haversine  # noqa: E402

RUTA = RAIZ / "data" / "estaciones.json"
LONGITUD_L1_M = 18828

texto = RUTA.read_text(encoding="utf-8")
datos = json.loads(texto)
est = {e["id"]: e for e in datos["estaciones"]}
tramos_l1 = [t for t in datos["tramos"] if t["origen"].startswith("L1_")]


def recta(t):
    a, b = est[t["origen"]], est[t["destino"]]
    return haversine(a["lat"], a["lon"], b["lat"], b["lon"])


k = LONGITUD_L1_M / sum(recta(t) for t in tramos_l1)

# Se cambian solo los números de cada línea de la L1, para no reformatear el resto del JSON
for t in tramos_l1:
    dist = round(recta(t) * k)
    tiempo = round(21.5 + dist / 11.47)
    patron = (r'("origen": "%s", "destino": "%s", "distancia_m": )\d+(, "tiempo_s": )\d+'
              % (t["origen"], t["destino"]))
    texto = re.sub(patron, r"\g<1>%d\g<2>%d" % (dist, tiempo), texto)

RUTA.write_text(texto, encoding="utf-8")

total_s = sum(t["tiempo_s"] for t in json.loads(texto)["tramos"] if t["origen"].startswith("L1_"))
print(f"K = {k:.3f}  ->  L1 = {LONGITUD_L1_M} m, {total_s / 60:.1f} min")
