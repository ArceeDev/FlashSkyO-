/* Si el feed trae escaños pero aún no votos, ordena las tarjetas por escaños y marca los votos como no disponibles (no se inventa nada). */
(() => {
  "use strict";
  const prev = window.N29_render;
  window.N29_render = (estado, fase) => {
    if (prev) prev(estado, fase);
    if (!estado || fase !== "recuento") return;
    const P = window.PARTIDOS, e = id => estado.partidos[id]?.escanos || 0;
    if (P.reduce((a, p) => a + (estado.partidos[p.id]?.votos || 0), 0) > 0) return;
    [...P].sort((a, b) => e(b.id) - e(a.id)).forEach((p, i) => {
      const el = document.querySelector('.card[data-id="' + p.id + '"]'); if (!el) return;
      el.style.order = i; el.classList.toggle("lidera", i === 0 && e(p.id) > 0);
      const v = el.querySelector('[data-k="votos"]'); if (v) v.textContent = "–";
    });
    const k = document.getElementById("kpi3-n"), l = document.getElementById("kpi3-l");
    if (k) k.textContent = "–"; if (l) l.textContent = "votos aún no disponibles";
  };
})();
