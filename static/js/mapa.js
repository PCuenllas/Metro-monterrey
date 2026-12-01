// mapa.js: dibuja la red con Leaflet, rellena los selectores,
// pide la ruta a /ruta y la muestra en el panel y en el mapa.

// ---------- MAPA BASE ----------
// Mapa fijo: sin zoom ni desplazamiento. La vista se ajusta sola para que
// se vean todas las estaciones (ver encuadrarRed()).
const mapa = L.map("mapa", {
  zoomControl: false,       // sin botones + / -
  dragging: false,          // no se puede arrastrar
  scrollWheelZoom: false,   // sin zoom con la rueda
  doubleClickZoom: false,   // sin zoom con doble clic
  touchZoom: false,         // sin zoom con dos dedos
  boxZoom: false,           // sin zoom con Mayús + arrastrar
  keyboard: false,          // sin mover/zoom con el teclado
  zoomSnap: 0.1             // permite un zoom intermedio para que la red encaje mejor
}).setView([25.71, -100.31], 12);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap"
}).addTo(mapa);

const capaRed = L.layerGroup().addTo(mapa);   // líneas y estaciones
let capaRuta = null;                           // ruta calculada (se rehace en cada consulta)

// ---------- BOTÓN "QUITAR RUTA" (esquina inferior derecha del mapa) ----------
// Es un control de Leaflet; empieza oculto y solo se muestra cuando hay una ruta dibujada.
let btnQuitarRuta = null;

const ControlQuitarRuta = L.Control.extend({
  options: { position: "bottomright" },
  onAdd: function () {
    btnQuitarRuta = L.DomUtil.create("button", "boton-quitar-ruta");
    btnQuitarRuta.type = "button";
    btnQuitarRuta.textContent = "Salir";
    btnQuitarRuta.hidden = true;
    // Evita que el clic o el scroll sobre el botón muevan el mapa
    L.DomEvent.disableClickPropagation(btnQuitarRuta);
    L.DomEvent.on(btnQuitarRuta, "click", quitarRuta);
    return btnQuitarRuta;
  }
});
new ControlQuitarRuta().addTo(mapa);

function quitarRuta() {
  if (capaRuta) {
    mapa.removeLayer(capaRuta);
    capaRuta = null;
  }
  secResultado.hidden = true;     // también se oculta el resultado del panel
  btnQuitarRuta.hidden = true;
}

// Datos de /datos, guardados para usarlos al pintar la ruta
let DATOS = null;
let nodosPorId = {};

// ---------- ELEMENTOS DE LA PÁGINA ----------
const selOrigen   = document.getElementById("origen");
const selDestino  = document.getElementById("destino");
const optAccesible = document.getElementById("opt-accesible");
const optMenosEscalas = document.getElementById("opt-menosescalas");
const optHora     = document.getElementById("opt-hora");
const btnCalcular = document.getElementById("btn-calcular");
const secResultado = document.getElementById("resultado");
const divResumen  = document.getElementById("resumen");
const olPasos     = document.getElementById("pasos");
const secError    = document.getElementById("error");

// ---------- UTILIDADES ----------
function tieneCoordenadas(e) {
  return e && e.lat !== null && e.lon !== null && e.lat !== undefined && e.lon !== undefined;
}

function colorLinea(linea) {
  return DATOS.lineas[linea] ? DATOS.lineas[linea].color : "#555555";
}

function mostrarError(mensaje) {
  secResultado.hidden = true;
  secError.textContent = mensaje;
  secError.hidden = false;
}

function ocultarError() {
  secError.hidden = true;
  secError.textContent = "";
}

function formatearTiempo(segundos) {
  const min = Math.floor(segundos / 60);
  const s = Math.round(segundos % 60);
  return s ? `${min} min ${s} s` : `${min} min`;
}

// ---------- DIBUJAR LA RED ----------
function dibujarRed() {
  capaRed.clearLayers();

  // Tramos: una polilínea del color de la línea (solo si ambos extremos tienen lat/lon)
  for (const t of DATOS.tramos) {
    const a = nodosPorId[t.origen];
    const b = nodosPorId[t.destino];
    if (!tieneCoordenadas(a) || !tieneCoordenadas(b)) continue;
    L.polyline([[a.lat, a.lon], [b.lat, b.lon]], {
      color: colorLinea(a.linea),
      weight: 6,
      opacity: 0.8
    }).addTo(capaRed);
  }

  // Estaciones: un marcador por nombre (las de transbordo tienen varios nodos en el mismo sitio)
  const yaDibujadas = new Set();
  for (const e of DATOS.estaciones) {
    if (!tieneCoordenadas(e) || yaDibujadas.has(e.nombre)) continue;
    yaDibujadas.add(e.nombre);

    const lineas = DATOS.estaciones
      .filter(x => x.nombre === e.nombre)
      .map(x => x.linea);
    const esTransbordo = lineas.length > 1;

    L.circleMarker([e.lat, e.lon], {
      radius: esTransbordo ? 8 : 6,
      color: esTransbordo ? "#1f2328" : colorLinea(e.linea),
      weight: 3,
      fillColor: "#ffffff",
      fillOpacity: 1
    })
      .bindTooltip(`${e.nombre} (L${lineas.join(", L")})`)
      .on("click", () => elegirDesdeMapa(e.nombre))
      .addTo(capaRed);
  }
}

// Ajusta la vista para que quepan todas las estaciones con coordenadas
function encuadrarRed() {
  const puntos = DATOS.estaciones
    .filter(tieneCoordenadas)
    .map(e => [e.lat, e.lon]);
  if (puntos.length > 0) {
    mapa.fitBounds(puntos, { padding: [30, 30], animate: false });
  }
}

// Clic en una estación del mapa: rellena origen y, después, destino
function elegirDesdeMapa(nombre) {
  if (!selOrigen.value || (selOrigen.value && selDestino.value)) {
    selOrigen.value = nombre;
    selDestino.value = "";
  } else {
    selDestino.value = nombre;
  }
}

// ---------- SELECTORES ----------
function rellenarSelectores() {
  const nombres = [...new Set(DATOS.estaciones.map(e => e.nombre))]
    .sort((a, b) => a.localeCompare(b, "es"));

  for (const sel of [selOrigen, selDestino]) {
    for (const nombre of nombres) {
      const opt = document.createElement("option");
      opt.value = nombre;
      opt.textContent = nombre;
      sel.appendChild(opt);
    }
  }
}

// ---------- CALCULAR RUTA ----------
async function calcularRuta() {
  ocultarError();

  const origen = selOrigen.value;
  const destino = selDestino.value;
  if (!origen || !destino) {
    mostrarError("Selecciona estación de origen y de destino.");
    return;
  }
  if (origen === destino) {
    mostrarError("El origen y el destino deben ser distintos.");
    return;
  }

  // Los nombres de los parámetros son los que lee app.py
  const params = new URLSearchParams({
    origen,
    destino,
    accesible: optAccesible.checked,
    menosEscalas: optMenosEscalas.checked
  });
  if (optHora.value) params.set("hora", optHora.value);

  btnCalcular.disabled = true;
  try {
    const resp = await fetch(`/ruta?${params}`);
    const datos = await resp.json();
    if (!resp.ok || datos.error) {
      mostrarError(datos.error ? datos.error.trim() : "No se ha podido calcular la ruta.");
      return;
    }
    mostrarResultado(datos);
  } catch (err) {
    mostrarError("No se ha podido conectar con el servidor.");
  } finally {
    btnCalcular.disabled = false;
  }
}

// ---------- MOSTRAR RESULTADO ----------
// Agrupa los pasos consecutivos de la misma línea en tramos de viaje
function agruparPorLinea(pasos) {
  const grupos = [];
  for (const p of pasos) {
    const ultimo = grupos[grupos.length - 1];
    if (ultimo && ultimo.linea === p.linea) {
      ultimo.estaciones.push(p.nombre);
    } else {
      grupos.push({ linea: p.linea, estaciones: [p.nombre] });
    }
  }
  return grupos;
}

function mostrarResultado(r) {
  // Resumen
  const nTransbordos = r.transbordos.length;
  divResumen.innerHTML = "";
  const lineasResumen = [
    `Tiempo estimado: ${formatearTiempo(r.tiempo_s)}`,
    `Transbordos: ${nTransbordos}`,
    `Nodos expandidos por A*: ${r.nodos_expandidos}`
  ];
  for (const texto of lineasResumen) {
    const p = document.createElement("p");
    p.textContent = texto;
    divResumen.appendChild(p);
  }

  // Pasos: un elemento por tramo en la misma línea
  olPasos.innerHTML = "";
  const grupos = agruparPorLinea(r.pasos);
  grupos.forEach((g, i) => {
    const li = document.createElement("li");
    li.style.borderLeft = `6px solid ${colorLinea(g.linea)}`;
    li.style.paddingLeft = "8px";

    const inicio = g.estaciones[0];
    const fin = g.estaciones[g.estaciones.length - 1];
    const paradas = g.estaciones.length - 1;
    li.textContent = paradas > 0
      ? `Línea ${g.linea}: ${inicio} → ${fin} (${paradas} ${paradas === 1 ? "parada" : "paradas"})`
      : `Línea ${g.linea}: ${inicio}`;

    if (i < grupos.length - 1) {
      li.textContent += ` · transbordo a Línea ${grupos[i + 1].linea}`;
    }
    olPasos.appendChild(li);
  });

  secResultado.hidden = false;
  dibujarRuta(r.camino);
  btnQuitarRuta.hidden = false;
}

// Dibuja la ruta en el mapa con los nodos que tienen coordenadas
function dibujarRuta(camino) {
  if (capaRuta) mapa.removeLayer(capaRuta);
  capaRuta = L.layerGroup().addTo(mapa);

  const puntos = [];
  for (const id of camino) {
    const n = nodosPorId[id];
    if (tieneCoordenadas(n)) puntos.push([n.lat, n.lon]);
  }
  if (puntos.length === 0) return;   // p. ej. ruta solo por la L1 mientras no tenga lat/lon

  L.polyline(puntos, { color: "#1c5fd6", weight: 9, opacity: 0.6 }).addTo(capaRuta);
  L.circleMarker(puntos[0], { radius: 9, color: "#1c5fd6", fillColor: "#1c5fd6", fillOpacity: 1 })
    .bindTooltip("Origen").addTo(capaRuta);
  L.circleMarker(puntos[puntos.length - 1], { radius: 9, color: "#b42318", fillColor: "#b42318", fillOpacity: 1 })
    .bindTooltip("Destino").addTo(capaRuta);

  // No se hace zoom sobre la ruta: el mapa siempre muestra la red completa.
}

// ---------- ARRANQUE ----------
async function iniciar() {
  try {
    const resp = await fetch("/datos");
    DATOS = await resp.json();
  } catch (err) {
    mostrarError("No se han podido cargar los datos del metro.");
    return;
  }

  nodosPorId = Object.fromEntries(DATOS.estaciones.map(e => [e.id, e]));
  dibujarRed();
  encuadrarRed();
  // Si cambia el tamaño de la ventana, se vuelve a encajar la red entera
  window.addEventListener("resize", () => {
    mapa.invalidateSize();
    encuadrarRed();
  });
  rellenarSelectores();
  btnCalcular.addEventListener("click", calcularRuta);
}

iniciar();
