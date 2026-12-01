"""h(n): tiempo mínimo posible desde n hasta la meta, en segundos.

h(n) = distancia en línea recta (haversine) hasta la meta más cercana / v

v es la mayor velocidad "en línea recta" de todos los tramos:
    v = max(recta(a, b) / tiempo_s(a, b))
Así, para cada tramo, recta(a, b) / v <= tiempo_s(a, b), que junto con la
desigualdad triangular de la distancia recta hace a h CONSISTENTE (y por
tanto ADMISIBLE): h(n) <= c(n, m) + h(m)  y  h(n) <= h*(n).
"""

from math import radians, sin, cos, asin, sqrt

R_TIERRA_M = 6_371_000


def haversine(lat1, lon1, lat2, lon2):
    """Distancia en línea recta, en metros, entre dos puntos geográficos."""
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * R_TIERRA_M * asin(sqrt(a))


def tiene_coordenadas(est):
    return est.get("lat") is not None and est.get("lon") is not None


def recta(grafo, a, b):
    ea, eb = grafo.nodos[a], grafo.nodos[b]
    return haversine(ea["lat"], ea["lon"], eb["lat"], eb["lon"])


def velocidad_maxima(grafo):
    """Mayor recta/tiempo de todos los tramos con coordenadas (m/s)."""
    v = 0.0
    for nodo, aristas in grafo.adyacencia.items():
        for vecino, tipo, datos in aristas:
            if tipo != "tramo":
                continue
            if not (tiene_coordenadas(grafo.nodos[nodo]) and tiene_coordenadas(grafo.nodos[vecino])):
                continue
            v = max(v, recta(grafo, nodo, vecino) / datos["tiempo_s"])
    return v


class Heuristica:
    def __init__(self, grafo, metas):
        self.grafo = grafo
        self.metas = [m for m in metas if tiene_coordenadas(grafo.nodos[m])]
        self.v = velocidad_maxima(grafo)  # m/s

    def __call__(self, nodo):
        est = self.grafo.nodos[nodo]
        # Sin coordenadas no se puede estimar: h = 0 es siempre admisible.
        # PROVISIONAL hasta que estén las coordenadas de la L1.
        if not self.metas or not tiene_coordenadas(est) or self.v == 0:
            return 0.0
        return min(recta(self.grafo, nodo, m) for m in self.metas) / self.v
