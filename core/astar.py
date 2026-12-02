
import heapq
from itertools import count


# Horas punta estimadas
HORAS_PUNTA = [("07:00", "09:30"), ("18:00", "20:30")]

CASTIGO_TRANSBORDO=600


def es_hora_punta(hora):

    if not hora:
        return False

    for hora_inicio, hora_fin in HORAS_PUNTA:
        if hora_inicio<=hora<=hora_fin:
            return True
    return False



def cuanto_cuesta(grafo, tipo, info, opciones):

    factores=grafo.factores
    punta=es_hora_punta(opciones.get("hora"))

    if tipo=="tramo":
        tiempo=info["tiempo_s"]

        if punta:
            tiempo=tiempo * factores["multiplicador_hora_punta_tramo"]

        return tiempo

    # Si no es un tramo, es un transbordo
    tiempo=info["tiempo_base_s"] + factores["penalizacion_transbordo_s"]

    if info.get("escaleras_largas"):
        tiempo=tiempo + factores["penalizacion_escaleras_largas_s"]

    if punta:
        tiempo=tiempo * factores["multiplicador_hora_punta_transbordo"]

    if opciones.get("accesible") and not info.get("tiene_ascensor"):
        tiempo=tiempo + factores["penalizacion_sin_ascensor_s"]

    if opciones.get("menosEscalas"):
        tiempo=tiempo + CASTIGO_TRANSBORDO

    return tiempo



def sacar_camino(de_donde_viene, estacion):

    camino=[estacion]

    # Vamos desde la meta hasta el inicio
    while de_donde_viene[estacion] is not None:
        estacion=de_donde_viene[estacion]
        camino.append(estacion)

    camino.reverse()
    return camino



def astar(grafo, inicio, meta, heuristica, opciones=None):

    if opciones is None:
        opciones={}

    nodos_inicio=grafo.nodos_de(inicio)
    nodos_meta=set(grafo.nodos_de(meta))

    if not nodos_inicio or not nodos_meta:
        return None

    h=heuristica(grafo, nodos_meta)
    contador=count()

    costes={}
    de_donde_viene={}
    pendientes=[]

    for nodo in nodos_inicio:
        costes[nodo]=0.0
        de_donde_viene[nodo]=None

        coste_estimado=h(nodo)
        heapq.heappush(pendientes, (coste_estimado, next(contador), nodo))


    visitados=set()
    nodos_expandidos=0

    while pendientes:

        coste_actual, numero, nodo_actual=heapq.heappop(pendientes)

        if nodo_actual in visitados:
            continue

        # Comprobamos si hemos llegado al destino
        if nodo_actual in nodos_meta:
            camino=sacar_camino(de_donde_viene, nodo_actual)
            return montar_respuesta(grafo, camino, costes[nodo_actual], nodos_expandidos)

        visitados.add(nodo_actual)
        nodos_expandidos+=1

        for nodo_vecino, tipo, info in grafo.vecinos(nodo_actual):

            if nodo_vecino in visitados:
                continue

            coste_nuevo=costes[nodo_actual] + cuanto_cuesta(grafo, tipo, info, opciones)

            if nodo_vecino not in costes or coste_nuevo<costes[nodo_vecino]:

                costes[nodo_vecino]=coste_nuevo
                de_donde_viene[nodo_vecino]=nodo_actual

                coste_estimado=coste_nuevo + h(nodo_vecino)
                heapq.heappush(pendientes, (coste_estimado, next(contador), nodo_vecino))

    return None



def montar_respuesta(grafo, camino, tiempo_total, nodos_expandidos):

    pasos=[]
    transbordos=[]

    for i in range(len(camino)-1):

        nodo_a=grafo.nodos[camino[i]]
        nodo_b=grafo.nodos[camino[i + 1]]

        if nodo_a["nombre"]==nodo_b["nombre"]:
            transbordo={
                "estacion": nodo_a["nombre"],
                "de": nodo_a["linea"],
                "a": nodo_b["linea"]
            }
            transbordos.append(transbordo)


    for nodo in camino:
        estacion=grafo.nodos[nodo]

        paso={
            "id": nodo,
            "nombre": estacion["nombre"],
            "linea": estacion["linea"]
        }

        pasos.append(paso)

    return {
        "camino": camino,
        "pasos": pasos,
        "tiempo_s": round(tiempo_total),
        "transbordos": transbordos,
        "nodos_expandidos": nodos_expandidos
    }

