import math

R=6371000
cosMty = math.cos(math.radians(25.68))

#pytagoras para calcular las distancais entre estaciones a partir de lat y lon
def distancia(lat1,lon1, lat2, lon2):
    dlat = lat2-lat1 
    dlon = lon2 - lon1
    y = math.radians(dlat)*R
    x = math.radians(dlon) * R*cosMty
    d = math.sqrt(x*x+y*y) 
    return d


def tiene_coordenadas(est):
    if est.get("lat")==None:
        return False
    elif est.get("lon") == None :
        return False
    else:
        return True

def recta(grafo,a, b):
    e1=grafo.nodos[a]
    e2 = grafo.nodos[b]
    resultado = distancia(e1["lat"],e1["lon"], e2["lat"], e2["lon"])
    return(resultado)


def velocidad_maxima(grafo):
    vmax=0.0
    for origen in grafo.adyacencia :
        for arista in grafo.adyacencia[origen]:
            destino = arista[0]
            tipo=arista[1]
            datos = arista[2]
            if tipo == "tramo":
                ok1 = tiene_coordenadas(grafo.nodos[origen])
                ok2 = tiene_coordenadas(grafo.nodos[destino])
                if ok1==True and ok2 == True:
                   dist = recta(grafo, origen,destino)
                   t = datos["tiempo_s"]
                   vel = dist/t
                   if vel>vmax :
                       vmax = vel

    return vmax



class Heuristica:
    def __init__(self, grafo, metas):
        self.grafo=grafo
        self.metas = []
        for m in metas:
            if tiene_coordenadas(grafo.nodos[m])==True:
                self.metas.append(m)
        self.v = velocidad_maxima(grafo)

    def __call__(self,nodo):
        if len(self.metas)==0:
            return 0.0
        if tiene_coordenadas(self.grafo.nodos[nodo]) == False :
            return 0.0
        if self.v == 0:
          return 0.0

        minimo = -1
        for m in self.metas :
            d = recta(self.grafo,nodo, m)
            if minimo==-1:
                minimo = d
            elif d < minimo:
                minimo=d

        h = minimo/self.v
        return h