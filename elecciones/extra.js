/* Secciones añadidas: bloques en directo, sondeo (media calculada), programas y panel completo por provincia. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const fmt = n => Math.round(n).toLocaleString("es-ES");
  const pct = (n, d = 1) => n.toLocaleString("es-ES", { minimumFractionDigits: d, maximumFractionDigits: d });
  const P = window.PARTIDOS, byId = Object.fromEntries(P.map(p => [p.id, p]));
  const E = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const KEYS = ["PP", "PSOE", "VOX", "FA"];
  const sum = a => a.reduce((x, y) => x + y, 0);
  const nombreProv = id => MAPA.prov.find(x => x.id === id).n.replace("Santa Cruz De", "Santa Cruz de");

  /* ---------- Sondeo: media calculada ---------- */
  const S = window.SONDEOS;
  function mediaV(peso) {
    const w = S.incluidas.map(p => peso(p.n)), tw = sum(w);
    return Object.fromEntries(KEYS.map(k => [k, S.incluidas.reduce((a, p, i) => a + w[i] * p.v[k], 0) / tw]));
  }
  function mediaEsc() {
    return Object.fromEntries(KEYS.map(k => [k, sum(S.incluidas.map(p => p.esc[k])) / S.incluidas.length]));
  }
  function pintarSondeo() {
    const simple = mediaV(() => 1), pond = mediaV(n => Math.sqrt(n)), esc = mediaEsc();
    const max = 40;
    const bar = (v, c, etq) => `<div class="b"><span class="l">${etq}</span><span class="t"><i style="width:${v / max * 100}%;background:${c}"></i></span><b>${pct(v)}%</b></div>`;
    const filas = KEYS.map(k => {
      const p = byId[k];
      return `<div class="grp" style="--c:${p.color}"><h4>${E(p.sig)}</h4>
        ${bar(pond[k], p.color, "Media ponderada")}
        ${bar(simple[k], p.color + "99", "Media simple")}
        ${bar(S.res2023.v[k], "#8a95b8", "Resultado 2023")}
        <p class="esc">Escaños: <b>${Math.round(esc[k])}</b> de media <small>(2023: ${S.res2023.esc[k]})</small></p></div>`;
    }).join("");
    const resto = 100 - sum(KEYS.map(k => pond[k]));
    const tabla = S.incluidas.map(p => `<tr><td>${E(p.quien)}</td><td>${E(p.campo)}</td><td class="n">${fmt(p.n)}</td>${KEYS.map(k => `<td class="n">${pct(p.v[k])}</td>`).join("")}</tr>`).join("") +
      `<tr class="med"><td colspan="3">Media simple</td>${KEYS.map(k => `<td class="n">${pct(simple[k])}</td>`).join("")}</tr>
       <tr class="med"><td colspan="3">Media ponderada por √muestra</td>${KEYS.map(k => `<td class="n">${pct(pond[k])}</td>`).join("")}</tr>
       <tr class="ref"><td colspan="3"><a href="${S.media_prensa.url}" target="_blank" rel="noopener">${E(S.media_prensa.quien)}</a> (contraste)</td>${KEYS.map(k => `<td class="n">${pct(S.media_prensa.v[k])}</td>`).join("")}</tr>`;
    $("#sondeo").innerHTML = `
      <div class="sec-cab"><h2>Sondeo: media de encuestas</h2><p>Media calculada con ${S.incluidas.length} encuestas independientes, fotos de noviembre de 2026.</p></div>
      <div class="sondeo-grid">${filas}</div>
      <p class="nota">Las encuestas consultadas desglosan solo a PP, PSOE, Vox y Frente Amplio. El resto de partidos suma de media un <b>${pct(resto)}%</b> y no aparece desglosado aquí.</p>
      <div class="tabla-wrap"><table class="tabla"><thead><tr><th>Encuestadora / medio</th><th>Campo</th><th class="n">Muestra</th>${KEYS.map(k => `<th class="n">${E(byId[k].sig)} %</th>`).join("")}</tr></thead><tbody>${tabla}</tbody></table></div>
      <details class="metodo"><summary>Cómo se calcula y qué se ha dejado fuera</summary>
        <p><b>Criterio.</b> Una encuesta por encuestadora (la más reciente), trabajo de campo terminado el 20-N o después y de 30 días como máximo, y sin promotor político. La media simple da el mismo peso a todas; la ponderada pesa cada una por la raíz de su muestra, para que las más grandes cuenten más sin tapar a las demás. Los escaños son la media de las estimaciones (punto medio cuando la encuesta da un rango).</p>
        <ul>${S.excluidas.map(x => `<li>${E(x)}</li>`).join("")}</ul>
        <p><b>Comprobación.</b> La media de El Periódico (${KEYS.map(k => `${E(byId[k].sig)} ${pct(S.media_prensa.v[k])}%`).join(", ")}) queda a menos de 1,5 puntos de la nuestra en cada partido. La columna de Frente Amplio se identificó por esa coincidencia, porque la tabla de origen no la etiqueta al extraerla.</p>
        <p><b>Límites.</b> Los sondeos son una estimación, no un resultado, y su error de muestreo ronda 2–3 puntos con estas muestras. Fuente de la tabla: <a href="${S.fuente}" target="_blank" rel="noopener">Wikipedia</a>. El dato de 2023 es del Ministerio del Interior.</p>
      </details>`;
  }

  /* ---------- Programas ---------- */
  let progSel = "PSOE";
  function pintarProgramas() {
    const ids = ["PSOE", "PP", "VOX", "FA", "PODEMOS", "ERC", "JUNTS", "BILDU", "PNV", "BNG", "SALF"].filter(id => PROGRAMAS[id]);
    const prog = PROGRAMAS[progSel], p = byId[progSel];
    const areas = [...new Set(prog.items.map(i => i[0]))];
    const cuerpo = areas.map(a => `<div class="area"><h4>${E(a)}</h4><ul>${prog.items.filter(i => i[0] === a).map(i => `<li>${E(i[1])} <span class="chip ${i[2] >= 2 ? "ok" : ""}">${i[2] >= 2 ? `${i[2]} fuentes` : "1 fuente"}</span></li>`).join("")}</ul></div>`).join("");
    $("#programas").innerHTML = `
      <div class="sec-cab"><h2>Qué propone cada partido</h2><p>Resumen de lo que recogen tres medios. «2 o 3 fuentes» indica que varias páginas lo confirman; «1 fuente» es un dato sin contrastar.</p></div>
      <div class="tabs" role="tablist">${ids.map(id => `<button role="tab" aria-selected="${id === progSel}" data-id="${id}" style="--c:${byId[id].color}">${E(byId[id].sig)}</button>`).join("")}</div>
      <div class="prog" style="--c:${p.color}"><h3>${E(p.nombre)}</h3><div class="areas">${cuerpo}</div>
        ${prog.nota ? `<p class="nota"><b>Ojo con las fuentes.</b> ${E(prog.nota)}</p>` : ""}</div>
      <p class="nota">Fuentes: ${PROG_FUENTES.map(f => `[${f.n}] <a href="${f.u}" target="_blank" rel="noopener">${E(f.t)}</a>`).join(" · ")}. No se han leído los documentos oficiales de los partidos.</p>`;
    $("#programas").querySelectorAll(".tabs button").forEach(b => b.addEventListener("click", () => { progSel = b.dataset.id; pintarProgramas(); }));
  }

  /* ---------- Panel completo por provincia ---------- */
  function ajustado(pv, seats) {
    const tot = sum(Object.values(pv)); let last = null, next = null;
    for (const k in pv) {
      if (!(tot && pv[k] / tot >= 0.03)) continue;
      const s = seats[k] || 0;
      if (s > 0) { const q = pv[k] / s; if (!last || q < last.q) last = { k, q }; }
      const qn = pv[k] / (s + 1); if (!next || qn > next.q) next = { k, q: qn, s };
    }
    return last && next ? { last, next, faltan: Math.max(0, (last.q - next.q) * (next.s + 1)) } : null;
  }
  window.N29_prov = (id, estado, fase, box) => {
    if (!id) { box.innerHTML = `<p class="vacio">Toca una provincia del mapa para ver todos sus votos y estadísticas.</p>`; return; }
    const nombre = nombreProv(id), esc = ESCANOS_PROV[id], pr = estado?.provincias?.[id];
    if (!pr || fase !== "recuento") {
      box.innerHTML = `<h3>${E(nombre)}</h3><p class="sub">${esc} ${esc === 1 ? "escaño" : "escaños"} en juego</p><p class="vacio">El recuento empieza a las 20:00. Entonces verás aquí todos los votos, el reparto de escaños y qué escaño está más ajustado.</p>`;
    } else {
      const filas = P.map(p => ({ p, v: pr.partidos[p.id].votos, e: pr.partidos[p.id].escanos })).sort((a, b) => b.v - a.v);
      const tot = sum(filas.map(f => f.v)) || 1, con = filas.filter(f => f.v > 0), sin = filas.filter(f => f.v === 0);
      const aj = ajustado(Object.fromEntries(filas.map(f => [f.p.id, f.v])), Object.fromEntries(filas.map(f => [f.p.id, f.e])));
      const ventaja = con.length > 1 ? (con[0].v - con[1].v) / tot * 100 : 100;
      const max = con[0] ? con[0].v : 1;
      box.innerHTML = `<h3>${E(nombre)}</h3><p class="sub">${esc} ${esc === 1 ? "escaño" : "escaños"} · ${pct(pr.escrutado)}% escrutado</p>
        <div class="pstats">
          <div><b>${fmt(tot)}</b><span>votos contados</span></div>
          <div><b>${con[0] ? E(con[0].p.sig) : "–"}</b><span>va primero</span></div>
          <div><b>${pct(ventaja)} pts</b><span>ventaja sobre el 2.º</span></div>
          <div><b>${fmt(tot / esc)}</b><span>votos por escaño (media)</span></div>
        </div>
        <table class="ptabla"><thead><tr><th>Partido</th><th class="n">Votos</th><th class="n">%</th><th class="n">Esc.</th></tr></thead><tbody>
        ${con.map(f => `<tr style="--c:${f.p.color}"><td><i></i>${E(f.p.sig)}<span class="bar"><s style="width:${f.v / max * 100}%"></s></span></td><td class="n">${fmt(f.v)}</td><td class="n">${pct(f.v / tot * 100)}</td><td class="n e">${f.e}</td></tr>`).join("")}
        </tbody></table>
        ${sin.length ? `<p class="mini">Sin votos en esta provincia: ${sin.map(f => E(f.p.sig)).join(", ")}.</p>` : ""}
        ${aj ? `<p class="mini"><b>Escaño más ajustado.</b> El último lo gana ${E(byId[aj.last.k].sig)}; el primero que queda fuera sería de ${E(byId[aj.next.k].sig)}, a unos ${fmt(aj.faltan)} votos.</p>` : ""}
        <p class="mini">No incluye votos en blanco, nulos ni otras candidaturas: el feed solo trae estos partidos.${estado.demo ? " <b>Datos simulados.</b>" : ""}</p>`;
    }
    if (window.innerWidth < 960) box.scrollIntoView({ behavior: "smooth", block: "nearest" });
  };

  /* ---------- Bloques y estadísticas en directo ---------- */
  window.N29_render = (estado, fase) => {
    const box = $("#directo"); if (!box) return;
    const n = id => estado?.partidos?.[id]?.escanos || 0, v = id => estado?.partidos?.[id]?.votos || 0;
    if (fase !== "recuento") {
      box.innerHTML = `<div class="sec-cab"><h2>En directo</h2><p>A las 20:00 empieza aquí el recuento: bloques frente a la mayoría de ${CONFIG.MAYORIA} escaños, provincias más reñidas y votos por escaño.</p></div>`;
      return;
    }
    const A = ["PP", "VOX"], B = ["PSOE", "FA", "PODEMOS"];
    const ea = sum(A.map(n)), eb = sum(B.map(n)), resto = sum(P.map(p => n(p.id))) - ea - eb;
    const total = Math.max(CONFIG.ESCANOS, ea + eb + resto), m = CONFIG.MAYORIA;
    const bloque = (tit, ids, e, c) => `<div class="bl" style="--c:${c}"><span>${tit}</span><b>${e}</b><small>${ids.map(i => byId[i].sig).join(" + ")}</small><em>${e >= m ? "mayoría absoluta" : `faltan ${m - e} para ${m}`}</em></div>`;
    const reñidas = Object.entries(estado.provincias || {}).map(([id, pr]) => {
      const vs = Object.entries(pr.partidos).map(([k, d]) => [k, d.votos]).sort((a, b) => b[1] - a[1]), t = sum(vs.map(x => x[1]));
      return t && vs[1] ? { id, a: vs[0][0], b: vs[1][0], marg: (vs[0][1] - vs[1][1]) / t * 100, esc: pr.escrutado } : null;
    }).filter(Boolean).sort((x, y) => x.marg - y.marg).slice(0, 6);
    const vpe = ["PP", "PSOE", "VOX", "FA"].map(id => ({ id, r: n(id) ? v(id) / n(id) : null }));
    box.innerHTML = `<div class="sec-cab"><h2>En directo</h2><p>Estadísticas calculadas sobre el recuento actual.${estado.demo ? " Datos simulados." : ""}</p></div>
      <div class="dir-grid">
        <div class="card2"><h4>Bloques y mayoría de ${m}</h4>
          <div class="pila"><i style="width:${ea / total * 100}%;background:${byId.PP.color}"></i><i style="width:${resto / total * 100}%;background:#5b6688"></i><i style="width:${eb / total * 100}%;background:${byId.PSOE.color}"></i><u style="left:${m / total * 100}%"></u></div>
          <div class="bls">${bloque("PP + Vox", A, ea, byId.PP.color)}${bloque("PSOE + Frente Amplio + Podemos", B, eb, byId.PSOE.color)}</div>
          <p class="mini">${resto} escaños quedan fuera de ambas sumas (nacionalistas y resto). Son sumas aritméticas, no pactos.</p></div>
        <div class="card2"><h4>Provincias más reñidas</h4>
          <ol class="rn">${reñidas.map(r => `<li><span>${E(nombreProv(r.id))}</span><small>${E(byId[r.a].sig)} y ${E(byId[r.b].sig)}</small><b>${pct(r.marg, 2)} pts</b></li>`).join("")}</ol></div>
        <div class="card2"><h4>Votos por escaño</h4>
          <ul class="vpe">${vpe.map(x => `<li style="--c:${byId[x.id].color}"><span>${E(byId[x.id].sig)}</span><b>${x.r ? fmt(x.r) : "–"}</b></li>`).join("")}</ul>
          <p class="mini">Cuántos votos le cuesta a cada partido un escaño de media. Cuanto menor, más rentable le sale el reparto.</p></div>
      </div>`;
  };

  document.addEventListener("DOMContentLoaded", () => { pintarSondeo(); pintarProgramas(); });
})();
