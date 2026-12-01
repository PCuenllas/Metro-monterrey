# Metro de Monterrey (Metrorrey) — Ruta óptima con A*

## Estructura del proyecto

```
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
```

## Cómo arrancar la web

### Requisitos

- Python 3.9 o superior (comprobar con `python3 --version`; en Windows, `python --version`).
- Conexión a internet: el mapa (Leaflet y OpenStreetMap) se carga desde la red.

### 1. Descargar el código

```bash
git clone https://github.com/PCuenllas/metro-monterrey.git
cd metro-monterrey
```

### 2. Crear y activar un entorno virtual (recomendado)

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

Windows (PowerShell):

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```



### 3. Instalar Flask

```bash
pip install flask
```

Es la única dependencia: A*, la heurística y el grafo están implementados a mano en `core/`.

### 4. Arrancar el servidor

Desde la carpeta raíz del proyecto (donde está `app.py`):

```bash
python app.py
```

### 5. Abrir la web

Abrir en el navegador: <http://127.0.0.1:5000>

Para parar el servidor, pulsar `Ctrl + C` en el terminal. Para salir del entorno virtual: `deactivate`.
