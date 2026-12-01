"""Carga data/estaciones.json y construye el grafo del metro.

Cada nodo es una pareja (estación, línea), identificada por su id: "L2_CUAUHTEMOC".
Una estación de transbordo tiene un nodo por línea, unidos por una arista de transbordo.
"""

import json
from collections import defaultdict
from pathlib import Path

RUTA_DATOS = Path(__file__).resolve().parent.parent / "data" / "estaciones.json"


class Grafo:
    def __init__(self, ruta=RUTA_DATOS):
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)

        self.factores = datos["factores_extra"]

        # nodos: id -> datos de la estación (nombre, linea, lat, lon, ascensor...)
        self.nodos = {e["id"]: e for e in datos["estaciones"]}

        # estaciones: nombre visible -> lista de ids (1 id, o 2 si es de transbordo)
        self.estaciones = defaultdict(list)
        for e in datos["estaciones"]:
            self.estaciones[e["nombre"]].append(e["id"])

        # adyacencia: id -> lista de aristas (vecino, tipo, datos)
        # Los tramos del JSON van en un solo sentido: se añaden los dos.
        self.adyacencia = defaultdict(list)
        for t in datos["tramos"]:
            self.adyacencia[t["origen"]].append((t["destino"], "tramo", t))
            self.adyacencia[t["destino"]].append((t["origen"], "tramo", t))
        for t in datos["transbordos"]:
            self.adyacencia[t["nodo_a"]].append((t["nodo_b"], "transbordo", t))
            self.adyacencia[t["nodo_b"]].append((t["nodo_a"], "transbordo", t))

    @property
    def listar_estaciones(self):
        """Nombres de estación sin repetir, para los desplegables."""
        return sorted(self.estaciones)

    def nodos_de(self, nombre):
        """Ids de una estación: ["L1_CUAUHTEMOC", "L2_CUAUHTEMOC"]."""
        return self.estaciones.get(nombre, [])

    def vecinos(self, nodo):
        return self.adyacencia[nodo]