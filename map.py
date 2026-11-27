import networkx as nx
import matplotlib.pyplot as plt

# Crear grafo
G = nx.Graph()

#LAS ESTACIONES DEL METRO QUE EN LA PRACTICA SON NODOS, SE AÑADEN DESDE LINEA 1 HASTA LINEA 3
#HAY ESTACIONES QUE SE COMPARTEN ENTRE LINEAS, ESTAN CON COMENTARIO
G.add_nodes_from([#LINEA 1
                  'TALLERES', 'SAN BERNABÉ', 'UNIDAD MODELO', 'AZTLÁN','PENITENCIARÍA', 'ALFONSO REYES',
                  'MITRAS', 'SÍMON BOLÍVAR','HOSPITAL', 'EDISON','CENTRAL', 'CUAUHTÉMOC','DEL GOLFO', 'FÉLIX U.GOMEZ',
                  'PARQUE FUNDIDORA', 'Y GRIEGA','LERDO DE TEJEDA', 'EXPOSICIÓN',
                  #LINEA 2
                  'SENDERO', 'SANTIAGO TAPIA','SAN NICOLAS', 'ANÁHUAC', 'UNIVERSIDAD', 'NIÑOS HÉROES', 'REGINA','GRAL. ANAYA',
                   'ALAMEDA', 'FUNDADORES','PADRE MIER', 'GRAL. I. ZARAGOZA',
                    
                  #LINEA3
                    
                  'SANTA LUCÍA', 'COL. OBRERA', 'METALÚRGICOS','COL. MODERNA', 'RUIZ CORTINES',
                   'LOS ANGELES', 'HOSPITAL METROPOLITANO'
                      ])

# Conexiones y costes
G.add_weighted_edges_from([
    
    #LINEA 1 
    #TIEMPO MEDIO ENTRE ESTACIONES ~4MIN SEGUN CALCULADORA DE METRO MONTERREY TOTAL 38MIN DE EXTREMO A EXTREMO
    #LOS PESOS QUE SE HAN AÑADIDO SON ESTIMACIONES DE DISTANCIAS ENCONTRADO EN INTERNET
    #PONER NOMBRE ESTACIONES CON TILDES todo EN MAYUSCULA

    ('TALLERES', 'SAN BERNABÉ', 1100),
    ('SAN BERNABÉ', 'UNIDAD MODELO', 850),
    ('UNIDAD MODELO', 'AZTLÁN', 900),
    ('AZTLÁN', 'PENITENCIARÍA', 800),
    ('PENITENCIARÍA', 'ALFONSO REYES', 950),
    ('ALFONSO REYES', 'MITRAS', 1000),
    ('MITRAS', 'SÍMON BOLÍVAR', 850),
    ('SÍMON BOLÍVAR', 'HOSPITAL', 750),
    ('HOSPITAL', 'EDISON', 950),
    ('EDISON', 'CENTRAL', 1050) ,
    ('CENTRAL', 'CUAUHTÉMOC', 800), ## CONEXION LINEA 1 CON LINEA 2 CUAUHTÉMOC
    ('CUAUHTÉMOC', 'DEL GOLFO', 850) ,   ## CONEXION LINEA 1 CON LINEA 2 CUAUHTÉMOC
    ('DEL GOLFO', 'FÉLIX U.GOMEZ', 900) ,## CONEXION LINEA 1 CON LINEA 3 FÉLIX U.GOMEZ
    ('FÉLIX U.GOMEZ', 'PARQUE FUNDIDORA', 1100), ## CONEXION LINEA 1 CON LINEA 3 FÉLIX U.GOMEZ
    ('PARQUE FUNDIDORA', 'Y GRIEGA', 1250),
    ('Y GRIEGA', 'ELOY CAVAZOS', 1750),
    ('ELOY CAVAZOS', 'LERDO DE TEJEDA', 1400),
    ('LERDO DE TEJEDA', 'EXPOSICIÓN', 1500),

    #LINEA 2, HAY QUE BUSCAR LAS DISTANCIAS Y PONERLAS

    ('SENDERO', 'SANTIAGO TAPIA', 1100),
    ('SANTIAGO TAPIA', 'SAN NICOLAS', 1100),
    ('SAN NICOLAS', 'ANÁHUAC', 1100),
    ('ANÁHUAC', 'UNIVERSIDAD', 1100),
    ('UNIVERSIDAD', 'NIÑOS HÉROES', 1100),
    ('NIÑOS HÉROES', 'REGINA', 1100),
    ('REGINA', 'GRAL. ANAYA', 1100),
    ('GRAL. ANAYA', 'CUAUHTÉMOC', 1100), ## CONEXION
    ('CUAUHTÉMOC', 'ALAMEDA', 1100),
    ('ALAMEDA', 'FUNDADORES', 1100),
    ('FUNDADORES', 'PADRE MIER', 1100),
    ('PADRE MIER', 'GRAL. I. ZARAGOZA', 1100),  ## CONEXION LINEA 2 CON LINEA 3  GRAL. I. ZARAGOZA


    #LINEA 3
    #HAY QUE BUSCAR LAS DISTANCIAS Y PONERLAS

    ('GRAL. I. ZARAGOZA', 'SANTA LUCÍA', 1100),     ## CONEXION LINEA 2 CON LINEA 3 GRAL. I. ZARAGOZA
    ('SANTA LUCÍA', 'COL. OBRERA', 1100),
    ('COL. OBRERA', 'FÉLIX U.GOMEZ', 1100), ## CONEXION LINEA 1 CON LINEA 3 FÉLIX U.GOMEZ
    ('FÉLIX U.GOMEZ', 'METALÚRGICOS', 1100), ## CONEXION LINEA 1 CON LINEA 3 FÉLIX U.GOMEZ
    ('METALÚRGICOS', 'COL. MODERNA', 1100),
    ('COL. MODERNA', 'RUIZ CORTINES', 1100),
    ('RUIZ CORTINES', 'LOS ANGELES', 1100),
    ('LOS ANGELES', 'HOSPITAL METROPOLITANO', 1100)
    
])


#POSICIONES DE CADA NODO QUE COINCIDE CON EL MAPA QUE NOS DAN
pos = {
    #LINEA 1
    "TALLERES": (349, 508),
    "SAN BERNABÉ": (383, 480),
    "UNIDAD MODELO": (417, 455),
    "AZTLÁN": (448, 432),
    "PENITENCIARÍA": (508, 392),
    "ALFONSO REYES": (508, 357),
    "MITRAS": (508, 319),
    "SÍMON BOLÍVAR": (508, 276),
    "HOSPITAL": (508, 230),
    "EDISON": (548, 229),
    "CENTRAL": (592, 229),
    "CUAUHTÉMOC": (634, 222),
    "DEL GOLFO": (688, 207),
    "FÉLIX U.GOMEZ": (744, 195),
    "PARQUE FUNDIDORA": (797, 174),
    "Y GRIEGA": (850, 155),
    "ELOY CAVAZOS": (905, 149),
    "LERDO DE TEJEDA": (953, 143),
    "EXPOSICIÓN": (998, 145),

    #LINEA 2
    "SENDERO": (741, 592),
    "SANTIAGO TAPIA": (738, 554),
    "SAN NICOLAS": (722, 511),
    "ANÁHUAC": (702, 453),
    "UNIVERSIDAD": (684, 411),
    "NIÑOS HÉROES": (668, 362),
    "REGINA": (654, 317),
    "GRAL. ANAYA": (642, 272),
    "ALAMEDA": (631, 175),
    "FUNDADORES": (624, 133),
    "PADRE MIER": (640, 100),
    "GRAL. I. ZARAGOZA": (674, 99),

    #LINEA 3
    "HOSPITAL METROPOLITANO": (870, 360),
    "LOS ANGELES": (837, 336),
    "RUIZ CORTINES": (804, 311),
    "COL. MODERNA": (764, 279),
    "METALÚRGICOS": (751, 240),
    "COL. OBRERA": (727, 154),
    "SANTA LUCÍA": (713, 120),
}

#COLORES DE CADA LINEA 
naranja = "#E89A09FF"
rojo = "#CE4128"
verde = "#2FB12FD4"    

#COLORES DE CADA LINEA
colores = {
    #LINEA 1 NARANJA
    "TALLERES": naranja,
    "SAN BERNABÉ": naranja,
    "UNIDAD MODELO": naranja,
    "AZTLÁN": naranja,
    "PENITENCIARÍA": naranja,
    "ALFONSO REYES": naranja,
    "MITRAS": naranja,
    "SÍMON BOLÍVAR": naranja,
    "HOSPITAL": naranja,   
    "EDISON": naranja,
    "CENTRAL": naranja,
    "CUAUHTÉMOC": naranja,
    "DEL GOLFO": naranja,
    "FÉLIX U.GOMEZ": naranja,
    "PARQUE FUNDIDORA": naranja,
    "Y GRIEGA": naranja,
    "ELOY CAVAZOS": naranja,
    "LERDO DE TEJEDA": naranja,
    "EXPOSICIÓN": naranja,

    #LINEA 2 VERDE
    "SENDERO": verde,
    "SANTIAGO TAPIA": verde,
    "SAN NICOLAS": verde,
    "ANÁHUAC": verde,
    "UNIVERSIDAD": verde,
    "NIÑOS HÉROES": verde,
    "REGINA": verde,
    "GRAL. ANAYA": verde,
    "ALAMEDA": verde,
    "FUNDADORES": verde,
    "PADRE MIER": verde,
    "GRAL. I. ZARAGOZA": verde,

    #LINEA 3 ROJA
    "HOSPITAL METROPOLITANO": rojo,
    "LOS ANGELES": rojo,
    "RUIZ CORTINES": rojo,
    "COL. MODERNA": rojo,
    "METALÚRGICOS": rojo,
    "COL. OBRERA": rojo,
    "SANTA LUCÍA": rojo,
}

#ASIGNACION DE LOS COLORES A LOS NODOS
colores_nodos = [colores[nodo] for nodo in G.nodes()]

#DIBUJA LOS NODOS EN SU POSICION Y COLOR ASIGNADO
nx.draw_networkx_nodes(G, pos, node_size=800, node_color=colores_nodos)
#DIBUJA LAS ARISTAS QUE CONECTAN LOS DIFERENTES NODOS/ESTACIONES
nx.draw_networkx_edges(G, pos)

#PONER LA ETIQUETA DEL NOMBRE EN EL CENTRO
labels_pos = {
    node: (x, y - 0.05)
    for node, (x, y) in pos.items()
}
#DIBUJAR LA ETIQUETA DE LOS NOMBRES DE LOS NODOS/ESTACIONES
nx.draw_networkx_labels(G, labels_pos, font_size=10)

#MOSTRAR todo LO ANTERIOR
plt.show()
