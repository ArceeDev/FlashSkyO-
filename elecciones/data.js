/* ============ CONFIGURACIÓN ============
   FEED_URL: URL de un JSON con los resultados reales (ver README en app.js, función normalizarFeed).
   Mientras esté vacío, la web funciona en MODO DEMOSTRACIÓN con datos simulados (y lo avisa en pantalla). */
window.CONFIG = {
  FEED_URL: "/api/resultados",
  REFRESH_MS: 15000,
  CIERRE: "20:00",
  TZ: "Europe/Madrid",
  ESCANOS: 350,
  MAYORIA: 176
};

/* Orden = de izquierda a derecha en el hemiciclo. `wl` = título del artículo en es.wikipedia (logo del partido), `logo` = (opcional) fichero de Wikimedia Commons que se usa si el artículo no trae logo,
   `wp` = título del artículo del líder (foto). Las imágenes se resuelven en el navegador; si fallan, sale un avatar. */
window.PARTIDOS = [
  { id:"FA",     sig:"Frente Amplio", nombre:"Frente Amplio (Sumar, IU, Comuns…)", color:"#E5007D", wl:"Sumar", logo:"Frente AMPLIO.svg",                              lider:"Ada Colau",        rol:"Candidata",              wp:"Ada_Colau",        base:7.0 },
  { id:"PODEMOS",sig:"Podemos",       nombre:"Podemos",                            color:"#9B4FD6", wl:"Podemos_(partido_político)", logo:"Logo de Podemos (2022).svg",         lider:"Irene Montero",     rol:"Candidata",              wp:"Irene_Montero",     base:3.0 },
  { id:"BILDU",  sig:"EH Bildu",      nombre:"Euskal Herria Bildu",                color:"#B7D433", wl:"Euskal_Herria_Bildu", logo:"Logo de EH Bildu (2023).svg",                lider:"Arnaldo Otegi",    rol:"Coordinador general",    wp:"Arnaldo_Otegi",    base:1.4 },
  { id:"ERC",    sig:"ERC",           nombre:"Esquerra Republicana",               color:"#FFB400", wl:"Esquerra_Republicana_de_Catalunya", logo:"ERC logo 2025.svg",  lider:"Gabriel Rufián",   rol:"Cabeza de lista (BCN)",  wp:"Gabriel_Rufián",   base:2.4 },
  { id:"BNG",    sig:"BNG",           nombre:"Bloque Nacionalista Galego",         color:"#7CC6EE", wl:"Bloque_Nacionalista_Galego",         lider:"Néstor Rego",      rol:"Portavoz nacional",      wp:"Néstor_Rego",      base:0.7 },
  { id:"PSOE",   sig:"PSOE",          nombre:"Partido Socialista Obrero Español",  color:"#EF2B2D", wl:"Partido_Socialista_Obrero_Español",  lider:"Pedro Sánchez",    rol:"Presidente del Gobierno",wp:"Pedro_Sánchez",    base:28.0 },
  { id:"PNV",    sig:"PNV",           nombre:"Partido Nacionalista Vasco",         color:"#3FAE6A", wl:"Partido_Nacionalista_Vasco",         lider:"Aitor Esteban",    rol:"Presidente del partido", wp:"Aitor_Esteban",    base:1.1 },
  { id:"JUNTS",  sig:"Junts",         nombre:"Junts per Catalunya",                color:"#1CC8C0", wl:"Junts_per_Catalunya", logo:"Junts per Catalunya.svg",                lider:"Míriam Nogueras",  rol:"Cabeza de lista (BCN)",  wp:"Míriam_Nogueras",  base:1.7 },
  { id:"SALF",   sig:"SALF",          nombre:"Se Acabó La Fiesta",                 color:"#FF6A2B", wl:"Se_Acabó_La_Fiesta",                 lider:"Alvise Pérez",     rol:"Cabeza de lista (MAD)",  wp:"Alvise_Pérez",     base:2.0 },
  { id:"PP",     sig:"PP",            nombre:"Partido Popular",                    color:"#2F8CF0", wl:"Partido_Popular_(España)", logo:"Logo del PP (2022).svg",           lider:"Alberto Núñez Feijóo", rol:"Presidente del partido", wp:"Alberto_Núñez_Feijóo", base:33.0 },
  { id:"VOX",    sig:"Vox",           nombre:"Vox",                                color:"#5BB82C", wl:"Vox_(partido_político)",             lider:"Santiago Abascal", rol:"Presidente del partido", wp:"Santiago_Abascal", base:14.0 }
];

/* Escaños por provincia (Congreso, 350). */
window.ESCANOS_PROV = {
  "01":4,"02":4,"03":12,"04":6,"05":3,"06":5,"07":8,"08":32,"09":4,"10":4,"11":9,"12":5,"13":5,"14":6,"15":8,"16":3,"17":6,"18":7,
  "19":3,"20":6,"21":5,"22":3,"23":5,"24":4,"25":4,"26":4,"27":4,"28":37,"29":11,"30":10,"31":5,"32":4,"33":7,"34":3,"35":8,"36":7,
  "37":4,"38":7,"39":5,"40":3,"41":12,"42":2,"43":6,"44":3,"45":6,"46":16,"47":5,"48":8,"49":3,"50":7,"51":1,"52":1
};
