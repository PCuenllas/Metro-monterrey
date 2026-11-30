metrorrey/
├── data/
│   └── estaciones.json     # nombre, línea(s), lat/lon, conexiones con tiempo/distancia
├── core/
│   ├── grafo.py            # carga el JSON y construye el grafo
│   ├── heuristica.py       # h(n): haversine / velocidad máx. del tren
│   └── astar.py            # A* implementado a mano (abierta/cerrada, g, h, f)
├── app.py                  # Flask: endpoint /ruta?origen=X&destino=Y
├── static/
│   ├── css/
│   │    └── estilos.css    # colores de las líneas, diseño de la interfaz
|   ├── js/
│   │   └── mapa.js         # Leaflet: dibuja estaciones, llama a /ruta y pinta el camino
│   └── img/                # logo, iconos de estación, etc.
├── templates/
|   └── index.html          # la página principal: selectores + mapa + resultado    
└── README.md               # instrucciones de ejecución (apartado 5 de la memoria)