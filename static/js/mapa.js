

const mapa = L.map("mapa").setView([25.69, -100.31], 12);

L.titleLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap"
}).addTo(mapa);

const capaRed = L.layerGroup().addTo(mapa);
let capaRuta = null;
