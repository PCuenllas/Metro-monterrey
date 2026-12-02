"""A* para buscar el camino más rápido en el metro. El coste va en segundos."""

import heapq
from itertools import count

# horas punta (P4 tiene que confirmarlas)
HORAS_PUNTA = [("07:00", "09:30"), ("18:00", "20:30")]

# segundos de más por cada transbordo si el usuario quiere menos transbordos
CASTIGO_TRANSBORDO = 600


def es_hora_punta(hora):
    if not hora:
        return  False
    for empieza, acaba in HORAS_PUNTA:
        if  empieza <= hora <= acaba:
            return True
    return False


def cuanto_cuesta(grafo, tipo ,info , opciones):
    """Lo que se tarda en pasar de una estación a la de al lado (o en hacer un transbordo).

    Solo se suman cosas o se multiplica por números mayores que 1, así que el
    coste nunca baja del tiempo normal y la heurística sigue valiendo.
    """
    extras = grafo.factores
    punta = es_hora_punta( opciones.get("hora") )

    if tipo ==  "tramo":
        tiempo = info["tiempo_s"]
        if punta:
            tiempo = tiempo * extras["multiplicador_hora_punta_tramo"]
        return tiempo

    # si no es tramo, es un transbordo
    tiempo = info["tiempo_base_s"] + extras["penalizacion_transbordo_s"]
    if info.get("escaleras_largas"):
        tiempo = tiempo +  extras["penalizacion_escaleras_largas_s"]
    if punta:
        tiempo =  tiempo * extras["multiplicador_hora_punta_transbordo"]
    if opciones.get("accesible") and not info.get("tiene_ascensor"):
        tiempo = tiempo + extras["penalizacion_sin_ascensor_s"]
    if opciones.get("menosEscalas"):
        tiempo =  tiempo +  CASTIGO_TRANSBORDO
    return tiempo


def sacar_camino(de_donde_viene, estacion):
    # vamos hacia atrás desde la meta hasta el inicio y luego le damos la vuelta
    camino  =  [estacion]
    while de_donde_viene[estacion] is not None:
        estacion = de_donde_viene[estacion]
        camino.append(estacion)
    camino.reverse()
    return camino


def astar(grafo, inicio, meta, heuristica, opciones=None):
    """inicio y meta son nombres de estación, por ejemplo "Cuauhtémoc".

    Si la estación es de transbordo tiene un nodo por cada línea, así que se
    puede empezar en cualquiera y se llega cuando se alcanza cualquiera.
    """
    if opciones is None:
        opciones= {}
    salidas = grafo.nodos_de(inicio)
    llegadas= set(grafo.nodos_de(meta))
    if not salidas or not llegadas:
        return None

    h = heuristica(grafo, llegadas)
    contador = count()  # para que no compare estaciones si dos f son iguales

    g = {}               # lo que llevamos gastado hasta cada estación
    de_donde_viene= {}
    pendientes = []      # lista abierta: (f, contador, estacion)
    for estacion in salidas:
        g[estacion] = 0.0
        de_donde_viene[estacion] = None
        heapq.heappush(pendientes, (h(estacion), next(contador), estacion))

    visitadas =set()    # lista cerrada
    vistas = 0

    while pendientes:
        f, _, actual = heapq.heappop(pendientes)
        if actual in visitadas:
            # ya la habíamos sacado antes con un coste mejor
            continue

        # se mira si es la meta al sacarla, no al meterla
        if actual in llegadas:
            camino =sacar_camino(de_donde_viene , actual)
            return montar_respuesta(grafo, camino,  g[actual] ,vistas)

        visitadas.add(actual)
        vistas += 1

        for vecina, tipo, info in grafo.vecinos(actual):
            if vecina in visitadas:
                continue
            nuevo_g = g[actual] + cuanto_cuesta(grafo, tipo, info, opciones)
            if vecina not in g or nuevo_g < g[vecina]:
                g[vecina] =  nuevo_g
                de_donde_viene[vecina]= actual
                heapq.heappush(pendientes, (nuevo_g + h(vecina),next(contador) ,  vecina))

    return None


def montar_respuesta(grafo, camino, tiempo_total, vistas):
    pasos = []
    transbordos = []
    for i in range(len(camino) - 1):
        a= grafo.nodos[camino[i]]
        b= grafo.nodos[camino[i + 1]]
        if a["nombre"] == b["nombre"]:
            transbordos.append({"estacion": a["nombre"], "de": a["linea"], "a": b["linea"]})
    for estacion in camino:
        datos = grafo.nodos[estacion]
        pasos.append({"id": estacion, "nombre": datos["nombre"], "linea": datos["linea"]})
    return {
        "camino": camino,
        "pasos": pasos,
        "tiempo_s": round(tiempo_total),
        "transbordos": transbordos,
        "nodos_expandidos": vistas,
    }
    
