/* Sección "Últimas noticias": titulares de RSS públicos vía /api/noticias. Cada titular enlaza al medio original. */
(() => {
  "use strict";
  const sec = document.createElement("section");
  sec.id = "noticias"; sec.className = "bloque";
  const ref = document.getElementById("directo");
  (ref && ref.parentNode ? ref.parentNode : document.querySelector("main") || document.body).insertBefore(sec, ref ? ref.nextSibling : null);
  const hora = iso => new Date(iso).toLocaleTimeString("es-ES", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Madrid" });
  function pintar(d) {
    sec.textContent = "";
    const cab = document.createElement("div"); cab.className = "sec-cab";
    const h = document.createElement("h2"); h.textContent = "Últimas noticias";
    const p = document.createElement("p"); p.textContent = "Titulares de las elecciones recogidos de los RSS públicos de " + (d.medios || []).join(", ") + ". Cada titular lleva al medio original.";
    cab.append(h, p); sec.append(cab);
    const ul = document.createElement("ul"); ul.className = "noti";
    for (const n of d.noticias || []) {
      const li = document.createElement("li"), a = document.createElement("a"), m = document.createElement("span");
      a.href = n.enlace; a.target = "_blank"; a.rel = "noopener noreferrer"; a.textContent = n.titulo;
      m.textContent = hora(n.fecha) + " · " + n.medio;
      li.append(m, a); ul.append(li);
    }
    sec.append(ul);
    if (!(d.noticias || []).length) { const v = document.createElement("p"); v.className = "nota"; v.textContent = "Aún no hay titulares de las elecciones en estos medios."; sec.append(v); }
  }
  async function cargar() {
    try { const r = await fetch("/api/noticias"); if (!r.ok) throw 0; pintar(await r.json()); }
    catch { if (!sec.firstChild) { sec.textContent = ""; const p = document.createElement("p"); p.className = "nota"; p.textContent = "No se pudieron cargar las noticias; reintentando…"; sec.append(p); } }
  }
  cargar(); setInterval(cargar, 60000);
})();
