from flask import Flask,jsonify,request, render_template

from core.grafo import Grafo

from core.heuristica import Heuristica

from core.astar import astar

import json
from pathlib import Path

app = Flask(__name__)

# Ruta del JSON, calculada desde la carpeta donde está app.py
RUTA_JSON = Path(__file__).parent / "data" / "estaciones.json"

# Se lee una sola vez, al arrancar el servidor
with open(RUTA_JSON, encoding="utf-8") as f:
    DATOS = json.load(f)

# /datos devuelve el JSON entero: lo usa mapa.js para dibujar el mapa
@app.route("/datos")
def datos():
    return jsonify(DATOS)

G = Grafo("data/estaciones.json")

@app.route("/")

def index():
    return render_template("index.html")

@app.route("/estaciones")

def estaciones():
    return jsonify(G.listar_estaciones)

@app.route("/ruta")

def ruta():
    origen = request.args.get("origen")
    destino = request.args.get("destino")

    if not origen or not destino:
        return jsonify({"error":" Selecciona origen/destino"}), 400
    # origen y destino son NOMBRES de estación ("Cuauhtémoc"), no ids de nodo
    if origen not in G.estaciones or destino not in G.estaciones:
        return jsonify({"error":" No existe origen/destino"}), 404
    if origen==destino:
        return jsonify({"error":" Elige diferente origen/destino"}), 400

    opciones={
        "accesible":    request.args.get("accesible")=="true",
        "menosEscalas": request.args.get("menosEscalas")=="true",
        "hora":         request.args.get("hora"),
    }

    resultado= astar(
        grafo=G,
        inicio=origen,
        meta=destino,
        heuristica=Heuristica,
        opciones=opciones,
    )

    if resultado is None:
        return jsonify({"error":"No se ha encontrado estaciones"}),404
    
    return jsonify(resultado)

if __name__ == "__main__":
    app.run(debug=True)
