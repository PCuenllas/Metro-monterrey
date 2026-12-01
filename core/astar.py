"""Algoritmo A* sobre el grafo del metro. Coste g(n) en segundos."""

import heapq
from itertools import count

# Franjas de hora punta (PENDIENTE de confirmar por P4 y citar fuente)
HORAS_PUNTA = [("07:00", "09:30"), ("18:00", "20:30")]

# Penalización extra por transbordo con la opción "menos transbordos" (s)
PENALIZACION_MENOS_ESCALAS_S = 600


def es_hora_punta(hora):
    if not hora:
        return False
    return any(ini <= hora <= fin for ini, fin in HORAS_PUNTA)


def coste(grafo, tipo, datos, opciones):
    """c(n, m): coste de recorrer una arista, en segundos.

    Todos los factores son >= 1 o sumas positivas: solo pueden AUMENTAR el
    coste base, así que la heurística (calculada con los tiempos base) sigue
    siendo admisible y consistente.
    """
    f = grafo.factores
    punta = es_hora_punta(opciones.get("hora"))

    if tipo == "tramo":
        c = datos["tiempo_s"]
        if punta:
            c *= f["multiplicador_hora_punta_tramo"]
        return c

    # transbordo
    c = datos["tiempo_base_s"] + f["penalizacion_transbordo_s"]
    if datos.get("escaleras_largas"):
        c += f["penalizacion_escaleras_largas_s"]
    if punta:
        c *= f["multiplicador_hora_punta_transbordo"]
    if opciones.get("accesible") and not datos.get("tiene_ascensor"):
        c += f["penalizacion_sin_ascensor_s"]
    if opciones.get("menosEscalas"):
        c += PENALIZACION_MENOS_ESCALAS_S
    return c


def reconstruir(padre, nodo):
    camino = [nodo]
    while padre[nodo] is not None:
        nodo = padre[nodo]
        camino.append(nodo)
    return camino[::-1]


def astar(grafo, inicio, meta, heuristica, opciones=None):
    """inicio y meta son NOMBRES de estación ("Cuauhtémoc").

    Una estación de transbordo tiene varios nodos: se puede empezar en
    cualquiera (g = 0) y se llega a la meta al alcanzar cualquiera.
    """
    opciones = opciones or {}
    nodos_inicio = grafo.nodos_de(inicio)
    metas = set(grafo.nodos_de(meta))
    if not nodos_inicio or not metas:
        return None

    h = heuristica(grafo, metas)
    desempate = count()          # evita comparar nodos cuando f empata

    g = {}
    padre = {}
    abierta = []                 # montículo de (f, desempate, nodo)
    for n in nodos_inicio:
        g[n] = 0.0
        padre[n] = None
        heapq.heappush(abierta, (h(n), next(desempate), n))

    cerrada = set()
    expandidos = 0

    while abierta:
        f_n, _, n = heapq.heappop(abierta)
        if n in cerrada:         # entrada antigua: ya se expandió con un g mejor
            continue

        if n in metas:           # se comprueba al SACAR, no al generar
            camino = reconstruir(padre, n)
            return resultado(grafo, camino, g[n], expandidos)

        cerrada.add(n)
        expandidos += 1

        for m, tipo, datos in grafo.vecinos(n):
            if m in cerrada:
                continue
            g_nuevo = g[n] + coste(grafo, tipo, datos, opciones)
            if m not in g or g_nuevo < g[m]:
                g[m] = g_nuevo
                padre[m] = n
                heapq.heappush(abierta, (g_nuevo + h(m), next(desempate), m))

    return None


def resultado(grafo, camino, tiempo_s, expandidos):
    pasos, transbordos = [], []
    for a, b in zip(camino, camino[1:]):
        if grafo.nodos[a]["nombre"] == grafo.nodos[b]["nombre"]:
            transbordos.append({"estacion": grafo.nodos[a]["nombre"],
                                "de": grafo.nodos[a]["linea"], "a": grafo.nodos[b]["linea"]})
    for n in camino:
        e = grafo.nodos[n]
        pasos.append({"id": n, "nombre": e["nombre"], "linea": e["linea"]})
    return {
        "camino": camino,
        "pasos": pasos,
        "tiempo_s": round(tiempo_s),
        "transbordos": transbordos,
        "nodos_expandidos": expandidos,
    }