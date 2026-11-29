// Titulares de RSS públicos de medios (solo título, enlace, medio y hora; cada noticia enlaza al original).
const FEEDS = [
  ["El País", "https://feeds.elpais.com/mrss-s/pages/ep/site/elpais.com/section/espana/portada"],
  ["elDiario.es", "https://www.eldiario.es/rss/"],
  ["20minutos", "https://www.20minutos.es/rss/"],
  ["Europa Press", "https://www.europapress.es/rss/rss.aspx?ch=66"],
  ["El Mundo", "https://e00-elmundo.uecdn.es/elmundo/rss/espana.xml"],
  ["La Vanguardia", "https://www.lavanguardia.com/rss/politica.xml"],
];
const TEMA = /elecci|29[- ]?n\b|escrutinio|urnas|colegios electorales|participaci[oó]n|jornada electoral|resultados electorales|sondeo/i;
const ENT = { "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&#39;": "'", "&apos;": "'" };
const limpia = s => String(s || "").replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1").replace(/<[^>]+>/g, "")
  .replace(/&(amp|lt|gt|quot|apos|#39);/g, m => ENT[m]).replace(/&#(\d+);/g, (_, n) => String.fromCharCode(+n)).replace(/\s+/g, " ").trim();
const tag = (x, t) => { const m = x.match(new RegExp("<" + t + "[^>]*>([\\s\\S]*?)</" + t + ">", "i")); return m ? limpia(m[1]) : ""; };

async function leer([medio, url]) {
  try {
    const r = await fetch(url, { headers: { "User-Agent": "Mozilla/5.0 (compatible; noche-electoral-rss)", Accept: "application/rss+xml, application/xml, text/xml" }, signal: AbortSignal.timeout(7000) });
    if (!r.ok) return [];
    const xml = await r.text();
    return (xml.match(/<item[\s>][\s\S]*?<\/item>/gi) || []).map(it => {
      const titulo = tag(it, "title"), enlace = tag(it, "link") || tag(it, "guid"), t = Date.parse(tag(it, "pubDate") || tag(it, "dc:date"));
      return { medio, titulo, enlace, t };
    }).filter(n => n.titulo && /^https:\/\//.test(n.enlace) && Number.isFinite(n.t) && TEMA.test(n.titulo));
  } catch { return []; }
}

module.exports = async (req, res) => {
  const lotes = await Promise.all(FEEDS.map(leer));
  const vistos = new Set(), ahora = Date.now();
  const noticias = lotes.flat().filter(n => n.t <= ahora + 3600e3 && n.t >= ahora - 48 * 3600e3)
    .sort((a, b) => b.t - a.t).filter(n => { const k = n.enlace; if (vistos.has(k)) return false; vistos.add(k); return true; })
    .slice(0, 24).map(n => ({ medio: n.medio, titulo: n.titulo, enlace: n.enlace, fecha: new Date(n.t).toISOString() }));
  res.setHeader("Cache-Control", "public, s-maxage=60, stale-while-revalidate=120");
  res.status(200).json({ noticias, medios: FEEDS.map(f => f[0]) });
};
