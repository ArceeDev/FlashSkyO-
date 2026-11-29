/* Predicción del público: cada visitante reparte los 350 escaños y la participación; se guarda en Supabase
   (RPC p29n_votar / p29n_agregado, la tabla no es legible desde el navegador) y se muestra la media. */
(() => {
  "use strict";
  const SB = "https://ryiapcoiughdhfnarail.supabase.co/rest/v1/rpc/";
  const KEY = "sb_publishable_kjIN1cPNldjmAa2nCkCD-A_Bna3j93g"; // clave pública (publishable), sin permisos de lectura de la tabla
  const CIERRE = Date.parse("2026-11-29T20:00:00+01:00");
  const URL_WEB = "https://noche-electoral-29n-arcewebs.vercel.app";
  const TOT = 350;
  const $ = s => document.querySelector(s);
  const P = window.PARTIDOS, byId = Object.fromEntries(P.map(p => [p.id, p]));
  const K = [["PP", "pp"], ["PSOE", "psoe"], ["VOX", "vox"], ["FA", "fa"]];
  const pct = (n, d = 1) => Number(n).toLocaleString("es-ES", { minimumFractionDigits: d, maximumFractionDigits: d });
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch { } }
  };
  const uuid = () => (crypto.randomUUID ? crypto.randomUUID() : "xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx".replace(/x/g, () => ((Math.random() * 16) | 0).toString(16)));
  let cid = store.get("p29n_cid"); if (!cid) { cid = uuid(); store.set("p29n_cid", cid); }

  const rpc = async (fn, body) => {
    const r = await fetch(SB + fn, { method: "POST", headers: { apikey: KEY, "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });
    if (!r.ok) throw new Error((await r.json().catch(() => ({}))).message || "Error " + r.status);
    return r.json();
  };

  // Valores iniciales: media de escaños de las encuestas incluidas (si existe), si no un reparto neutro.
  function inicial() {
    const guardada = JSON.parse(store.get("p29n_mia") || "null");
    if (guardada) return guardada;
    const S = window.SONDEOS, o = { pp: 130, psoe: 105, vox: 55, fa: 30, part: 70 };
    if (S && S.incluidas && S.incluidas.length) K.forEach(([id, k]) => { o[k] = Math.round(S.incluidas.reduce((a, p) => a + p.esc[id], 0) / S.incluidas.length); });
    return o;
  }
  const v = inicial();
  const cerrado = () => Date.now() >= CIERRE;

  function fila([id, k]) {
    const p = byId[id];
    return `<label class="pr-fila" style="--c:${p.color}"><span class="pr-n">${p.sig}</span>
      <input type="range" min="0" max="${TOT}" value="${v[k]}" data-k="${k}" aria-label="Escaños de ${p.sig}">
      <output id="o-${k}">${v[k]}</output></label>`;
  }
  function pintar() {
    const box = $("#prediccion"); if (!box) return;
    box.innerHTML = `
      <div class="sec-cab"><h2>Haz tu predicción</h2><p>Reparte los 350 escaños y di cuánta gente votará. Se suma a la <b>predicción del público</b>. No es una encuesta: la hace quien entra aquí.</p></div>
      <div class="pr-grid">
        <form class="card2 pr-form" id="pr-form">
          ${K.map(fila).join("")}
          <div class="pr-resto">Resto de partidos: <b id="pr-resto">0</b> escaños</div>
          <label class="pr-fila pr-part"><span class="pr-n">Participación</span>
            <input type="range" min="50" max="90" step="0.5" value="${v.part}" data-k="part" aria-label="Participación final">
            <output id="o-part">${pct(v.part)}%</output></label>
          <button class="pr-btn" type="submit" ${cerrado() ? "disabled" : ""}>${cerrado() ? "Predicciones cerradas (20:00)" : "Publicar mi predicción"}</button>
          <p class="mini" id="pr-msg" aria-live="polite"></p>
          <div class="pr-share" id="pr-share" hidden></div>
        </form>
        <div class="card2" id="pr-pub"><h4>Predicción del público</h4><p class="mini">Cargando…</p></div>
      </div>`;
    const form = $("#pr-form");
    form.addEventListener("input", e => {
      const k = e.target.dataset.k; if (!k) return;
      let n = +e.target.value;
      if (k !== "part") {
        const otros = K.reduce((a, [, kk]) => a + (kk === k ? 0 : v[kk]), 0);
        n = Math.min(n, TOT - otros); e.target.value = n;
      }
      v[k] = n; $("#o-" + k).textContent = k === "part" ? pct(n) + "%" : n; resto();
    });
    form.addEventListener("submit", enviar);
    resto(); agregado();
    if (store.get("p29n_mia")) compartir();
  }
  const resto = () => { const r = $("#pr-resto"); if (r) r.textContent = TOT - K.reduce((a, [, k]) => a + v[k], 0); };

  async function enviar(e) {
    e.preventDefault();
    const msg = $("#pr-msg"), btn = e.submitter; btn.disabled = true; msg.textContent = "Enviando…";
    try {
      await rpc("p29n_votar", { p_client: cid, p_pp: v.pp, p_psoe: v.psoe, p_vox: v.vox, p_fa: v.fa, p_part: v.part });
      store.set("p29n_mia", JSON.stringify(v)); msg.textContent = "¡Listo! Tu predicción ya cuenta. Puedes cambiarla hasta las 20:00.";
      compartir(); agregado();
    } catch (err) { msg.textContent = /cerrado/.test(err.message) ? "Las predicciones se cerraron a las 20:00." : "No se pudo guardar. Inténtalo de nuevo."; }
    btn.disabled = cerrado();
  }

  function compartir() {
    const t = `Mi predicción del 29-N: ${K.map(([id, k]) => `${byId[id].sig} ${v[k]}`).join(" · ")} · participación ${pct(v.part)}%. ¿Y la tuya? 🗳️`;
    const box = $("#pr-share"); if (!box) return; box.hidden = false;
    box.innerHTML = `<a class="pr-btn pr-x" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text=${encodeURIComponent(t)}&url=${encodeURIComponent(URL_WEB)}">Compartir en X</a>
      <button type="button" class="pr-btn pr-sec" id="pr-copy">Copiar texto</button>`;
    $("#pr-copy").onclick = async () => { try { await navigator.clipboard.writeText(t + " " + URL_WEB); $("#pr-copy").textContent = "¡Copiado!"; } catch { $("#pr-copy").textContent = "No se pudo copiar"; } };
  }

  async function agregado() {
    const box = $("#pr-pub"); if (!box) return;
    try {
      const a = await rpc("p29n_agregado");
      if (!a.n) { box.innerHTML = `<h4>Predicción del público</h4><p class="mini">Aún no hay predicciones. Sé la primera persona.</p>`; return; }
      const max = Math.max(...K.map(([, k]) => a[k]), 1);
      box.innerHTML = `<h4>Predicción del público</h4><p class="mini"><b>${a.n.toLocaleString("es-ES")}</b> ${a.n === 1 ? "predicción" : "predicciones"} · media de escaños</p>
        ${K.map(([id, k]) => `<div class="pr-b" style="--c:${byId[id].color}"><span>${byId[id].sig}</span><i><s style="width:${a[k] / max * 100}%"></s></i><b>${pct(a[k], 0)}</b></div>`).join("")}
        <p class="mini">Participación media prevista: <b>${pct(a.particip)}%</b><br>Más gente cree que ganará: <b>${a.gana_pp >= a.gana_psoe ? "PP" : "PSOE"}</b></p>`;
    } catch { box.innerHTML = `<h4>Predicción del público</h4><p class="mini">No se pudo cargar ahora mismo.</p>`; }
  }

  document.addEventListener("DOMContentLoaded", () => { pintar(); setInterval(agregado, 30000); });
})();
