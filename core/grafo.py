
import json
from pathlib import Path


RUTA_DATOS=Path(__file__).resolve().parent.parent / "data" / "estaciones.json"


class Grafo:

    def __init__(self, ruta=RUTA_DATOS):
        with open(ruta, encoding="utf-8") as archivo:
            datos=json.load(archivo)

        self.factores=datos["factores_extra"]
        self.nodos={}

        for estacion in datos["estaciones"]:
            identificador=estacion["id"]
            self.nodos[identificador]=estacion
        self.estaciones={}


        
        for estacion in datos["estaciones"]:
            nombre=estacion["nombre"]

            if nombre not in self.estaciones:
                self.estaciones[nombre]=[]

            self.estaciones[nombre].append(estacion["id"])


        
        self.adyacencia={}


        for tramo in datos["tramos"]:
            origen=tramo["origen"]
            destino=tramo["destino"]


            if origen not in self.adyacencia:
                self.adyacencia[origen]=[]


            
            if destino not in self.adyacencia:
                self.adyacencia[destino]=[]

            self.adyacencia[origen].append((destino, "tramo", tramo))
            self.adyacencia[destino].append((origen, "tramo", tramo))
            
        for transbordo in datos["transbordos"]:
            nodo_a=transbordo["nodo_a"]
            nodo_b=transbordo["nodo_b"]

            if nodo_a not in self.adyacencia:
                self.adyacencia[nodo_a]=[]

            if nodo_b not in self.adyacencia:
                self.adyacencia[nodo_b]=[]

            self.adyacencia[nodo_a].append((nodo_b, "transbordo", transbordo))
            self.adyacencia[nodo_b].append((nodo_a, "transbordo", transbordo))

    @property
    def listar_estaciones(self):
        nombres=list(self.estaciones.keys())
        nombres.sort()
        return nombres

    def nodos_de(self, nombre):
        if nombre in self.estaciones:
            return self.estaciones[nombre]
        else:
            return []

    def vecinos(self, nodo):
        if nodo not in self.adyacencia:
            self.adyacencia[nodo]=[]

        return self.adyacencia[nodo]
