/* Predicción del público: cada visitante reparte los 350 escaños y la participación; se guarda en Supabase
   (RPC p29n_votar / p29n_agregado, la tabla no es legible desde el navegador) y se muestra la media.
   Cada valor se puede escribir a mano, ajustar con − / + o arrastrar el deslizador. */
(() => {
  "use strict";
  const SB = "https://ryiapcoiughdhfnarail.supabase.co/rest/v1/rpc/";
  const KEY = "sb_publishable_kjIN1cPNldjmAa2nCkCD-A_Bna3j93g"; // clave pública (publishable), sin permisos de lectura de la tabla
  const CIERRE = Date.parse("2026-11-29T20:00:00+01:00");
  const URL_WEB = "https://noche-electoral-29n-arcewebs.vercel.app";
  const TOT = 350, MAY = 176;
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

  // Valores iniciales: lo último que guardó esta persona; si no, la media de escaños de las encuestas; si no, un reparto neutro.
  function inicial() {
    try { const g = JSON.parse(store.get("p29n_mia") || "null"); if (g && K.every(([, k]) => Number.isFinite(g[k])) && Number.isFinite(g.part)) return g; } catch { }
    const S = window.SONDEOS, o = { pp: 130, psoe: 105, vox: 55, fa: 30, part: 70 };
    if (S && S.incluidas && S.incluidas.length) K.forEach(([id, k]) => { o[k] = Math.round(S.incluidas.reduce((a, p) => a + p.esc[id], 0) / S.incluidas.length); });
    return o;
  }
  const v = inicial();
  const cerrado = () => Date.now() >= CIERRE;
  const suma = (salvo) => K.reduce((a, [, k]) => a + (k === salvo ? 0 : v[k]), 0);

  function fila([id, k]) {
    const p = byId[id];
    return `<div class="pr-fila" style="--c:${p.color}">
      <label class="pr-n" for="n-${k}"><i></i>${p.sig}</label>
      <div class="pr-step">
        <button type="button" data-k="${k}" data-d="-1" aria-label="Quitar un escaño a ${p.sig}">−</button>
        <input id="n-${k}" type="number" inputmode="numeric" min="0" max="${TOT}" step="1" value="${v[k]}" data-k="${k}" aria-label="Escaños de ${p.sig}">
        <button type="button" data-k="${k}" data-d="1" aria-label="Añadir un escaño a ${p.sig}">+</button>
      </div>
      <input class="pr-rg" type="range" min="0" max="${TOT}" value="${v[k]}" data-k="${k}" aria-label="Deslizador de escaños de ${p.sig}" tabindex="-1">
    </div>`;
  }

  function pintar() {
    const box = $("#prediccion"); if (!box) return;
    box.innerHTML = `
      <div class="sec-cab pr-cab"><span class="pr-tag">Tu turno</span><h2>Haz tu predicción</h2>
        <p>Reparte los 350 escaños y di cuánta gente votará. Se suma a la <b>predicción del público</b>. No es una encuesta: la hace quien entra aquí.</p></div>
      <div class="pr-grid">
        <form class="card2 pr-form" id="pr-form" novalidate>
          <div class="pr-pila" id="pr-pila" aria-hidden="true">${K.map(([id, k]) => `<i data-k="${k}" style="background:${byId[id].color}"></i>`).join("")}<i data-k="resto" class="pr-rs"></i><u style="left:${MAY / TOT * 100}%"></u></div>
          <div class="pr-pila-leg"><span>0</span><span style="left:${MAY / TOT * 100}%">Mayoría ${MAY}</span><span>${TOT}</span></div>
          ${K.map(fila).join("")}
          <div class="pr-resto">Resto de partidos: <b id="pr-resto">0</b> escaños</div>
          <div class="pr-fila pr-part" style="--c:var(--gold)">
            <label class="pr-n" for="n-part"><i></i>Participación</label>
            <div class="pr-step">
              <button type="button" data-k="part" data-d="-0.5" aria-label="Bajar la participación">−</button>
              <input id="n-part" type="number" inputmode="decimal" min="40" max="100" step="0.1" value="${v.part}" data-k="part" aria-label="Participación final en porcentaje">
              <button type="button" data-k="part" data-d="0.5" aria-label="Subir la participación">+</button>
            </div>
            <input class="pr-rg" type="range" min="50" max="90" step="0.5" value="${v.part}" data-k="part" aria-label="Deslizador de participación" tabindex="-1">
          </div>
          <button class="pr-btn pr-go" id="pr-go" type="submit" ${cerrado() ? "disabled" : ""}>${cerrado() ? "Predicciones cerradas (20:00)" : "Publicar mi predicción"}</button>
          <p class="mini" id="pr-msg" aria-live="polite"></p>
          <div class="pr-share" id="pr-share" hidden></div>
        </form>
        <div class="card2 pr-pub" id="pr-pub"><h4>Predicción del público</h4><p class="mini">Cargando…</p></div>
      </div>`;
    const form = $("#pr-form");
    form.addEventListener("input", e => { const k = e.target.dataset.k; if (k) fijar(k, e.target.value, e.target); });
    form.addEventListener("change", e => { const k = e.target.dataset.k; if (k && e.target.type === "number") fijar(k, e.target.value); });
    form.addEventListener("click", e => { const b = e.target.closest("button[data-d]"); if (b) fijar(b.dataset.k, v[b.dataset.k] + +b.dataset.d); });
    form.addEventListener("submit", enviar);
    pintarPila(); agregado();
    if (store.get("p29n_mia")) compartir();
  }

  // Valida, ajusta y refleja un valor en todos sus controles. `origen` = el input que se está escribiendo (no se reescribe mientras se teclea).
  function fijar(k, bruto, origen) {
    const texto = String(bruto).replace(",", ".").trim();
    let n = texto === "" ? 0 : parseFloat(texto);
    if (!Number.isFinite(n)) n = 0;
    if (k === "part") n = Math.round(Math.min(100, Math.max(40, n)) * 10) / 10;
    else n = Math.min(Math.max(0, Math.round(n)), TOT - suma(k));
    v[k] = n;
    document.querySelectorAll(`[data-k="${k}"]`).forEach(el => {
      if (el.tagName !== "INPUT") return;
      if (el === origen && el.type === "number") return; // no pisar lo que se está tecleando; se normaliza al salir del campo (evento change)
      if (el.type === "range") el.value = Math.min(Math.max(n, +el.min), +el.max); else el.value = n;
    });
    pintarPila();
  }

  function pintarPila() {
    const pila = $("#pr-pila"); if (!pila) return;
    pila.querySelectorAll("i").forEach(i => {
      const k = i.dataset.k, e = k === "resto" ? TOT - suma() : v[k];
      i.style.width = (e / TOT * 100) + "%";
    });
    const r = $("#pr-resto"); if (r) r.textContent = TOT - suma();
  }

  async function enviar(e) {
    e.preventDefault();
    if (cerrado()) return;
    const msg = $("#pr-msg"), btn = $("#pr-go"); btn.disabled = true; msg.textContent = "Enviando…";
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
      const max = Math.max(...K.map(([, k]) => a[k]), MAY);
      box.innerHTML = `<h4>Predicción del público</h4>
        <p class="pr-n-tot"><b>${a.n.toLocaleString("es-ES")}</b> ${a.n === 1 ? "predicción" : "predicciones"}</p>
        <div class="pr-bars">${K.map(([id, k]) => `<div class="pr-b" style="--c:${byId[id].color}"><span>${byId[id].sig}</span><i><s style="width:${a[k] / max * 100}%"></s><u style="left:${MAY / max * 100}%"></u></i><b>${pct(a[k], 0)}</b></div>`).join("")}</div>
        <p class="mini">La línea marca la mayoría absoluta (${MAY}). Participación media prevista: <b>${pct(a.particip)}%</b>. Más gente cree que ganará: <b>${a.gana_pp >= a.gana_psoe ? "PP" : "PSOE"}</b>.</p>`;
    } catch { box.innerHTML = `<h4>Predicción del público</h4><p class="mini">No se pudo cargar ahora mismo.</p>`; }
  }

  document.addEventListener("DOMContentLoaded", () => { pintar(); setInterval(agregado, 30000); });
})();
