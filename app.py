from flask import Flask,jsonify,request, render_template

from core.grafo import Grafo

from core.heuristica import Heuristica

from core.astar import astar

app = Flask(__name__)

G = grafo("data/estaciones.json")

@app.route("/")

def index():
    return render_template("index.html")

@app.route("estaciones")

def estaciones():
    return jsonify(G.listar_estaciones)

@app.route("/ruta")

def ruta():
    origen = request.args.get("origen")
    destino = request.args.get("destino")

    if not origen or not destino:
        return jsonify({"error":" Selecciona origen/destino"}), 400
    if origen not in G.nodos or destino not in G.nodos:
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
    app.run(debug="True")
