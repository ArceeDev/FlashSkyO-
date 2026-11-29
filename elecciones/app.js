/* Noche electoral 29-N · Elecciones generales 2026
   Fases (hora de Madrid):
   - antes de las 20:00  → votación abierta: participación en directo y cuenta atrás.
   - desde las 20:00     → recuento en directo: votos, % y escaños (proyección).
   Fuente de datos: CONFIG.FEED_URL (JSON) o, si está vacío, simulación (MODO DEMO, avisado en pantalla).

   Formato esperado del feed (normalizarFeed lo adapta):
   { "participacion": 68.2, "escrutado": 42.5,
     "partidos": { "PP": { "votos": 1234567, "escanos": 120 }, ... },
     "provincias": { "28": { "escrutado": 55, "partidos": { "PP": { "votos": 100000, "escanos": 12 } } } } } */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const fmt = n => Math.round(n).toLocaleString("es-ES");
  const pct = (n, d = 1) => n.toLocaleString("es-ES", { minimumFractionDigits: d, maximumFractionDigits: d });
  const P = window.PARTIDOS, byId = Object.fromEntries(P.map(p => [p.id, p]));
  const qs = new URLSearchParams(location.search);

  /* ---------- Reloj de Madrid (admite ?hora=20:35 para probar) ---------- */
  const tFake = qs.get("hora");
  const t0 = Date.now();
  function madrid() {
    let d = new Date();
    if (tFake) { const [h, m] = tFake.split(":").map(Number); const base = new Date(); base.setHours(h, m || 0, 0, 0); d = new Date(base.getTime() + (Date.now() - t0)); }
    const parts = Object.fromEntries(new Intl.DateTimeFormat("es-ES", { timeZone: tFake ? "UTC" : CONFIG.TZ, hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false, day: "numeric", month: "numeric" }).formatToParts(d).map(x => [x.type, x.value]));
    const h = +parts.hour % 24, m = +parts.minute, s = +parts.second;
    const sec = h * 3600 + m * 60 + s;
    return { h, m, s, sec, txt: `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`, desde20: (sec - 20 * 3600) / 60 };
  }

  /* ---------- Simulación determinista (solo demo) ---------- */
  const rnd = seed => () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
  const CAT = ["08", "17", "25", "43"], EUS = ["01", "20", "48"], NAV = ["31"], GAL = ["15", "27", "32", "36"];
  const SUR = ["04", "11", "14", "18", "21", "23", "29", "41", "06", "10", "45", "13", "02", "30", "51", "52", "12", "03"];
  const INT = ["05", "09", "24", "34", "37", "40", "42", "47", "49", "16", "19", "44", "22", "44", "50", "26", "39", "28"];
  const FINAL = {};
  (function construir() {
    const mapa = Object.fromEntries(MAPA.prov.map(p => [p.id, p]));
    for (const id in ESCANOS_PROV) {
      const r = rnd(+id * 7919 + 13), esc = ESCANOS_PROV[id];
      const w = {};
      for (const p of P) {
        let x = p.base * (0.72 + r() * 0.56);
        if (p.id === "ERC") x = CAT.includes(id) ? 17 * (0.8 + r() * 0.4) : 0;
        if (p.id === "JUNTS") x = CAT.includes(id) ? 15 * (0.8 + r() * 0.4) : 0;
        if (p.id === "BILDU") x = EUS.includes(id) ? 27 * (0.8 + r() * 0.4) : NAV.includes(id) ? 9 * (0.8 + r() * 0.4) : 0;
        if (p.id === "PNV") x = EUS.includes(id) ? 22 * (0.8 + r() * 0.4) : 0;
        if (p.id === "BNG") x = GAL.includes(id) ? 9 * (0.8 + r() * 0.4) : 0;
        if (p.id === "SALF" && ["51", "52"].includes(id)) x *= .5;
        if (p.id === "PSOE") { if (SUR.includes(id)) x *= 1.12; if (CAT.includes(id)) x *= 1.0; if (EUS.includes(id)) x *= .75; if (INT.includes(id)) x *= .9; }
        if (p.id === "PP") { if (INT.includes(id)) x *= 1.15; if (CAT.includes(id) || EUS.includes(id)) x *= .45; if (GAL.includes(id)) x *= 1.18; }
        if (p.id === "VOX") { if (INT.includes(id) || SUR.includes(id)) x *= 1.12; if (CAT.includes(id) || EUS.includes(id)) x *= .5; }
        if (p.id === "FA" || p.id === "PODEMOS") { if (["28", "08", "46", "35", "38"].includes(id)) x *= 1.35; }
        w[p.id] = x;
      }
      const tot = Object.values(w).reduce((a, b) => a + b, 0);
      const validos = esc * 68000 * (0.9 + r() * 0.2);
      const votos = {};
      for (const k in w) votos[k] = Math.round(validos * w[k] / (tot * 1.06));
      FINAL[id] = { id, esc, votos, validos: Math.round(validos), jit: 0.78 + r() * 0.5, nombre: mapa[id].n };
    }
  })();

  function dhondt(votos, esc, umbral = .03) {
    const tot = Object.values(votos).reduce((a, b) => a + b, 0), res = {};
    const el = Object.keys(votos).filter(k => tot && votos[k] / tot >= umbral);
    el.forEach(k => res[k] = 0);
    for (let i = 0; i < esc && el.length; i++) {
      let best = null, bv = -1;
      for (const k of el) { const v = votos[k] / (res[k] + 1); if (v > bv) { bv = v; best = k; } }
      res[best]++;
    }
    return res;
  }

  function simular(clock) {
    const m = clock.desde20;
    const part = (() => { // participación a lo largo del día
      const x = Math.min(1, Math.max(0, (clock.sec - 9 * 3600) / (20 * 3600 - 9 * 3600)));
      return 70.2 * (x * x * (3 - 2 * x));
    })();
    const c = m <= 0 ? 0 : Math.min(.998, 1 - Math.exp(-m / 32));
    const prov = {}, nac = Object.fromEntries(P.map(p => [p.id, { votos: 0, escanos: 0 }]));
    let escr = 0, wsum = 0;
    for (const id in FINAL) {
      const f = FINAL[id], cp = Math.min(1, c * f.jit), pv = {};
      let tot = 0;
      for (const k in f.votos) { pv[k] = Math.round(f.votos[k] * cp); tot += pv[k]; }
      const seats = c > 0 ? dhondt(pv, f.esc) : {};
      prov[id] = { escrutado: cp * 100, partidos: Object.fromEntries(P.map(p => [p.id, { votos: pv[p.id] || 0, escanos: seats[p.id] || 0 }])) };
      for (const p of P) { nac[p.id].votos += pv[p.id] || 0; nac[p.id].escanos += seats[p.id] || 0; }
      escr += cp * f.esc; wsum += f.esc;
    }
    return { participacion: part, escrutado: escr / wsum * 100, partidos: nac, provincias: prov, demo: true };
  }

  function normalizarFeed(j) {
    const out = { participacion: +j.participacion || 0, escrutado: +j.escrutado || 0, partidos: {}, provincias: j.provincias || {}, demo: false, nota: j.nota || "" };
    for (const p of P) out.partidos[p.id] = { votos: +(j.partidos?.[p.id]?.votos) || 0, escanos: +(j.partidos?.[p.id]?.escanos) || 0 };
    return out;
  }

  /* ---------- Imágenes (logos y fotos) desde Wikipedia, con caché y avatar de reserva ---------- */
  const imgCache = (() => { try { return JSON.parse(localStorage.getItem("29n_img") || "{}"); } catch { return {}; } })();
  async function wikiImg(titulo) {
    if (titulo.startsWith("commons:")) return "https://commons.wikimedia.org/wiki/Special:FilePath/" + encodeURIComponent(titulo.slice(8)).replace(/%20/g, "_") + "?width=300";
    if (titulo in imgCache) return imgCache[titulo];
    try {
      const r = await fetch(`https://es.wikipedia.org/w/api.php?action=query&redirects=1&prop=pageimages&piprop=thumbnail&pithumbsize=300&format=json&origin=*&titles=${encodeURIComponent(titulo)}`);
      const j = await r.json();
      const pg = Object.values(j.query?.pages || {})[0];
      imgCache[titulo] = pg?.thumbnail?.source || null;
    } catch { return null; }
    try { localStorage.setItem("29n_img", JSON.stringify(imgCache)); } catch { }
    return imgCache[titulo];
  }
  const iniciales = s => { const w = s.split(/\s+/); return (w[0][0] + (w.length > 1 ? w[w.length - 1][0] : "")).toUpperCase(); };
  function pintarImagenes() {
    document.querySelectorAll("[data-wiki]").forEach(async el => {
      if (el.dataset.ok) return;
      const url = await wikiImg(el.dataset.wiki);
      if (!url) return;
      const img = new Image();
      img.alt = ""; img.referrerPolicy = "no-referrer"; img.decoding = "async";
      img.onload = () => { el.dataset.ok = 1; el.textContent = ""; el.appendChild(img); };
      img.src = url;
    });
  }

  /* ---------- Construcción de la interfaz ---------- */
  let estado = null, fase = "pre", seleccion = null, colorear = true, orden = [];
  const cards = {};

  function crearTarjetas() {
    const cont = $("#partidos");
    cont.innerHTML = "";
    for (const p of P) {
      const el = document.createElement("article");
      el.className = "card"; el.style.setProperty("--c", p.color); el.dataset.id = p.id;
      el.innerHTML = `
        <div class="card__foto" data-wiki="${p.wp}" aria-hidden="true">${iniciales(p.lider)}</div>
        <div class="card__logo" data-wiki="${p.logo ? "commons:" + p.logo : p.wl}" title="${p.nombre}">${p.id.length <= 5 ? p.id : p.id.slice(0, 3)}</div>
        <div class="card__quien"><h3>${p.sig}</h3><p class="lider">${p.lider}</p><p class="rol">${p.rol}</p></div>
        <div class="card__num">
          <div class="esc"><b data-k="esc">–</b><span>escaños</span></div>
          <div class="vot"><b data-k="votos">–</b><span data-k="pct">–</span></div>
        </div>
        <div class="card__barra"><i data-k="barra"></i></div>`;
      el.addEventListener("click", () => { const f = $("#filtro"); f.value = p.id; filtrar(p.id); });
      cont.appendChild(el); cards[p.id] = el;
    }
  }

  function crearMapa() {
    const svg = $("#mapa");
    svg.setAttribute("viewBox", `0 0 ${MAPA.w} ${MAPA.h}`);
    svg.innerHTML = MAPA.prov.map(p => `<path class="prov" data-id="${p.id}" d="${p.d}"><title>${p.n}</title></path>`).join("") +
      `<text class="canarias" x="${MAPA.w * 0.03}" y="${MAPA.h * 0.80}">Canarias</text>`;
    svg.addEventListener("click", e => { const t = e.target.closest(".prov"); if (t) elegir(t.dataset.id); });
    svg.addEventListener("pointermove", e => {
      const t = e.target.closest(".prov"), tip = $("#tip");
      if (!t) { tip.hidden = true; return; }
      const f = FINAL[t.dataset.id], pr = estado?.provincias?.[t.dataset.id];
      const nombre = MAPA.prov.find(x => x.id === t.dataset.id).n.replace("Santa Cruz De", "Santa Cruz de");
      let lider = "";
      if (pr && fase === "recuento") { const g = ganador(pr); if (g) lider = ` · <b style="color:${byId[g].color}">${byId[g].sig}</b>`; }
      tip.innerHTML = `${nombre}${lider}<small>${ESCANOS_PROV[t.dataset.id]} escaños</small>`;
      const r = svg.getBoundingClientRect();
      tip.style.left = Math.min(r.width - 150, e.clientX - r.left + 14) + "px"; tip.style.top = (e.clientY - r.top + 14) + "px"; tip.hidden = false;
    });
    svg.addEventListener("pointerleave", () => $("#tip").hidden = true);
  }

  const ganador = pr => {
    let b = null, v = 0;
    for (const k in pr.partidos) if (pr.partidos[k].votos > v) { v = pr.partidos[k].votos; b = k; }
    return b;
  };

  function elegir(id) {
    seleccion = seleccion === id ? null : id;
    document.querySelectorAll(".prov").forEach(p => p.classList.toggle("sel", p.dataset.id === seleccion));
    detalleProvincia();
  }

  function detalleProvincia() {
    const box = $("#detalle");
    if (estado?.vacio && seleccion) { box.innerHTML = `<h3>${MAPA.prov.find(x => x.id === seleccion).n.replace("Santa Cruz De", "Santa Cruz de")}</h3><p class="sub">${ESCANOS_PROV[seleccion]} escaños en juego</p><p class="vacio">Aún no hay resultados oficiales. Aquí aparecerán todos los votos de la provincia.</p>`; return; }
    if (window.N29_prov) { window.N29_prov(seleccion, estado, fase, box); return; }
    if (!seleccion) { box.innerHTML = `<p class="vacio">Toca una provincia del mapa para ver su recuento.</p>`; return; }
    const pr = estado?.provincias?.[seleccion];
    const nombre = MAPA.prov.find(x => x.id === seleccion).n.replace("Santa Cruz De", "Santa Cruz de");
    const esc = ESCANOS_PROV[seleccion];
    if (!pr || fase !== "recuento") { box.innerHTML = `<h3>${nombre}</h3><p class="sub">${esc} escaños en juego</p><p class="vacio">El recuento empieza a las 20:00.</p>`; return; }
    const tot = Object.values(pr.partidos).reduce((a, b) => a + b.votos, 0) || 1;
    const filas = P.map(p => ({ p, ...pr.partidos[p.id] })).filter(x => x.votos > 0).sort((a, b) => b.votos - a.votos).slice(0, 6);
    box.innerHTML = `<h3>${nombre}</h3><p class="sub">${esc} escaños · ${pct(pr.escrutado)}% escrutado</p>` +
      filas.map(x => `<div class="fila" style="--c:${x.p.color}"><span class="n">${x.p.sig}</span><span class="b"><i style="width:${x.votos / tot * 100}%"></i></span><span class="v">${pct(x.votos / tot * 100)}%</span><span class="e">${x.escanos}</span></div>`).join("");
  }

  /* ---------- Hemiciclo ---------- */
  const HEMI = (() => {
    const filas = 10, pts = [], R = 1, r0 = .52, tot = CONFIG.ESCANOS;
    const radios = Array.from({ length: filas }, (_, i) => r0 + (R - r0) * i / (filas - 1));
    const sum = radios.reduce((a, b) => a + b, 0);
    radios.forEach((r, i) => {
      const n = i === filas - 1 ? tot - pts.length + 0 : Math.round(tot * r / sum);
      const nn = i === filas - 1 ? tot - (pts.length) : n;
      for (let j = 0; j < nn; j++) { const a = Math.PI * (1 - (nn === 1 ? .5 : j / (nn - 1))); pts.push({ a, x: Math.cos(a) * r, y: -Math.sin(a) * r }); }
    });
    pts.sort((p, q) => q.a - p.a);
    return pts;
  })();
  function crearHemiciclo() {
    const svg = $("#hemi");
    svg.setAttribute("viewBox", "-1.1 -1.12 2.2 1.22");
    svg.innerHTML = HEMI.map((p, i) => `<circle class="seat" data-i="${i}" cx="${p.x.toFixed(4)}" cy="${p.y.toFixed(4)}" r=".0235"/>`).join("") +
      `<line class="mayoria" x1="0" y1="-1.08" x2="0" y2="-.36"/>`;
  }
  function pintarHemiciclo() {
    const asientos = [];
    for (const p of P) { const n = fase === "recuento" ? (estado.partidos[p.id].escanos || 0) : 0; for (let i = 0; i < n; i++) asientos.push(p.color); }
    document.querySelectorAll(".seat").forEach((c, i) => { c.style.fill = asientos[i] || ""; c.classList.toggle("on", !!asientos[i]); });
  }

  /* ---------- Render principal ---------- */
  function render() {
    const clock = madrid();
    fase = clock.desde20 >= 0 ? "recuento" : "pre";
    const vacio = !!estado?.vacio;
    if (vacio) fase = "pre";
    document.body.dataset.fase = fase;
    $("#reloj").textContent = clock.txt;
    const demo = estado?.demo;
    $("#aviso").hidden = !demo;

    const esc = estado || { participacion: 0, escrutado: 0, partidos: {}, provincias: {} };
    $("#fase-titulo").textContent = vacio && clock.desde20 >= 0 ? "Esperando resultados oficiales" : fase === "pre" ? "Votación en curso" : "Recuento en directo";
    $("#kpi1-n").textContent = vacio ? "–" : fase === "pre" ? pct(esc.participacion) + "%" : pct(esc.escrutado) + "%";
    $("#kpi1-l").textContent = vacio ? "sin datos oficiales" : fase === "pre" ? "participación hasta ahora" : "escrutado";
    $("#kpi2-n").textContent = vacio ? (clock.desde20 < 0 ? cuenta(clock) : "–") : fase === "pre" ? cuenta(clock) : pct(esc.participacion) + "%";
    $("#kpi2-l").textContent = vacio && clock.desde20 >= 0 ? "" : fase === "pre" ? "para el cierre de urnas (20:00)" : "participación";
    const tv = P.reduce((a, p) => a + (esc.partidos[p.id]?.votos || 0), 0);
    $("#kpi3-n").textContent = fase === "recuento" ? fmt(tv) : "–";
    $("#kpi3-l").textContent = "votos contados";
    $("#progreso i").style.width = (fase === "pre" ? esc.participacion : esc.escrutado) + "%";

    // tarjetas
    const sorted = [...P].sort((a, b) => fase === "recuento" ? (esc.partidos[b.id].votos - esc.partidos[a.id].votos) : P.indexOf(a) - P.indexOf(b));
    if (fase === "pre") sorted.sort((a, b) => b.base - a.base);
    const maxV = Math.max(1, ...P.map(p => esc.partidos[p.id]?.votos || 0));
    sorted.forEach((p, i) => {
      const el = cards[p.id], d = esc.partidos[p.id] || { votos: 0, escanos: 0 };
      el.style.order = i;
      const on = fase === "recuento";
      el.querySelector('[data-k="esc"]').textContent = on ? d.escanos : "–";
      el.querySelector('[data-k="votos"]').textContent = on ? fmt(d.votos) : "–";
      el.querySelector('[data-k="pct"]').textContent = on && tv ? pct(d.votos / tv * 100) + "%" : "sin datos";
      el.querySelector('[data-k="barra"]').style.width = on ? d.votos / maxV * 100 + "%" : "0%";
      el.classList.toggle("lidera", on && i === 0 && tv > 0);
    });

    // mapa
    document.querySelectorAll(".prov").forEach(p => {
      const pr = esc.provincias?.[p.dataset.id];
      const g = fase === "recuento" && colorear && pr ? ganador(pr) : null;
      p.style.fill = g && pr.partidos[g].votos > 0 ? byId[g].color : "";
      p.classList.toggle("tinta", !!(g && pr.partidos[g].votos > 0));
    });
    $("#leyenda").innerHTML = fase === "recuento" && colorear ? P.filter(p => Object.values(esc.provincias || {}).some(pr => ganador(pr) === p.id && pr.partidos[p.id].votos > 0)).map(p => `<span><i style="background:${p.color}"></i>${p.sig}</span>`).join("") : "";

    pintarHemiciclo();
    const lider = sorted[0], maxE = Math.max(...P.map(p => esc.partidos[p.id]?.escanos || 0));
    $("#hemi-num").textContent = fase === "recuento" ? P.reduce((a, p) => a + (esc.partidos[p.id]?.escanos || 0), 0) : "0";
    $("#hemi-txt").textContent = fase === "recuento" && maxE ? `escaños asignados · mayoría en ${CONFIG.MAYORIA}` : `Mayoría absoluta: ${CONFIG.MAYORIA} de ${CONFIG.ESCANOS}`;
    if (seleccion) detalleProvincia();
    aplicarFiltro();
    if (window.N29_render) window.N29_render(estado, fase);
    if (vacio && clock.desde20 >= 0) { const q = $("#directo .sec-cab p"); if (q) q.textContent = "Esperando resultados oficiales. Esta sección se rellenará cuando haya datos."; }
  }

  function cuenta(c) {
    const s = Math.max(0, 20 * 3600 - c.sec), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    return `${h}:${String(m).padStart(2, "0")}:${String(x).padStart(2, "0")}`;
  }

  /* ---------- Filtro por partido (resalta provincias donde gana) ---------- */
  let filtroId = "";
  function filtrar(id) { filtroId = id; aplicarFiltro(); }
  function aplicarFiltro() {
    document.querySelectorAll(".card").forEach(c => c.classList.toggle("dim", !!filtroId && c.dataset.id !== filtroId));
    document.querySelectorAll(".prov").forEach(p => {
      const pr = estado?.provincias?.[p.dataset.id];
      p.classList.toggle("dim", !!filtroId && fase === "recuento" && pr && ganador(pr) !== filtroId);
    });
  }

  /* ---------- Datos ---------- */
  async function actualizar() {
    const clock = madrid();
    if (CONFIG.FEED_URL) {
      try { const r = await fetch(CONFIG.FEED_URL + (CONFIG.FEED_URL.includes("?") ? "&" : "?") + "t=" + Date.now(), { cache: "no-store" }); if (!r.ok) throw 0; estado = normalizarFeed(await r.json()); $("#estado-feed").textContent = estado.nota || ("Datos oficiales · actualizado " + clock.txt.slice(0, 5)); }
      catch (e) { $("#estado-feed").textContent = "Sin conexión con el feed oficial; reintentando…"; estado = estado || { participacion: 0, escrutado: 0, partidos: Object.fromEntries(P.map(p => [p.id, { votos: 0, escanos: 0 }])), provincias: {}, demo: false, vacio: true }; }
    } else if (qs.has("demo") || tFake) {
      estado = simular(clock);
      $("#estado-feed").textContent = "Simulación · no son resultados reales";
    } else {
      estado = { participacion: 0, escrutado: 0, partidos: Object.fromEntries(P.map(p => [p.id, { votos: 0, escanos: 0 }])), provincias: {}, demo: false, vacio: true };
      $("#estado-feed").textContent = "Sin fuente oficial conectada: no se muestran cifras.";
    }
    render();
  }

  function init() {
    crearTarjetas(); crearMapa(); crearHemiciclo(); detalleProvincia();
    const f = $("#filtro");
    f.innerHTML = `<option value="">Todos los partidos</option>` + P.map(p => `<option value="${p.id}">${p.sig}</option>`).join("");
    f.addEventListener("change", () => filtrar(f.value));
    $("#colorear").addEventListener("change", e => { colorear = e.target.checked; render(); });
    pintarImagenes();
    actualizar();
    setInterval(() => { const c = madrid(); $("#reloj").textContent = c.txt; if (fase === "pre" && c.desde20 < 0) $("#kpi2-n").textContent = cuenta(c); }, 1000);
    setInterval(actualizar, CONFIG.FEED_URL ? CONFIG.REFRESH_MS : 5000);
  }
  document.addEventListener("DOMContentLoaded", init);
})();
