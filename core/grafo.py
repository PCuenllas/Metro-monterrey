"""Carga data/estaciones.json y construye el grafo del metro (antes en map.py)."""

import json
from pathlib import Path

import networkx as nx

RUTA_DATOS = Path(__file__).resolve().parent.parent / "data" / "estaciones.json"


def cargar_grafo(ruta=RUTA_DATOS):
    """Devuelve un nx.Graph con las estaciones como nodos y las conexiones como aristas.

    Atributos de nodo: lineas, pos_mapa, color.
    Atributos de arista: weight (distancia), linea.
    """
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)

    G = nx.Graph()

    # LAS ESTACIONES DEL METRO SON LOS NODOS
    # LAS ESTACIONES COMPARTIDAS ENTRE LINEAS TIENEN VARIAS LINEAS EN "lineas"
    for nombre, info in datos["estaciones"].items():
        color = datos["lineas"][info["lineas"][0]]["color"]
        G.add_node(
            nombre,
            lineas=info["lineas"],
            pos_mapa=tuple(info["pos_mapa"]),
            color=color,
        )

    # CONEXIONES Y COSTES
    for c in datos["conexiones"]:
        G.add_edge(c["origen"], c["destino"], weight=c["distancia"], linea=c["linea"])

    return G
