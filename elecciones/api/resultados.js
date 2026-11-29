// Proxy serverless: la clave vive solo en variables de entorno de Vercel.
// Env: FEED_UPSTREAM_URL (obligatoria), FEED_AUTH_HEADER (def. Authorization), FEED_AUTH_VALUE, FEED_FORMAT ("app")
const IDS = ["FA", "PODEMOS", "BILDU", "ERC", "BNG", "PSOE", "PNV", "JUNTS", "SALF", "PP", "VOX"];
const num = v => (Number.isFinite(+v) && +v >= 0 ? +v : 0);
const part = o => Object.fromEntries(IDS.map(id => [id, { votos: num(o?.[id]?.votos), escanos: num(o?.[id]?.escanos) }]));

// Adaptadores por formato. Añadir aquí el de Interior cuando se conozca su esquema real.
const ADAPTADORES = {
  app(j) {
    const prov = {};
    for (const [cod, p] of Object.entries(j.provincias || {}))
      if (/^\d{2}$/.test(cod)) prov[cod] = { escrutado: Math.min(100, num(p.escrutado)), partidos: part(p.partidos) };
    return { participacion: Math.min(100, num(j.participacion)), escrutado: Math.min(100, num(j.escrutado)), partidos: part(j.partidos), provincias: prov };
  },
};

module.exports = async (req, res) => {
  const url = process.env.FEED_UPSTREAM_URL;
  const adaptar = ADAPTADORES[process.env.FEED_FORMAT || "app"];
  if (!url || !adaptar) {
    // Sin feed conectado: datos manuales verificados por el usuario (api/manual.json), marcados con "nota".
    try { const m = require("./manual.json"); res.setHeader("Cache-Control", "public, s-maxage=10"); return res.status(200).json({ ...ADAPTADORES.app(m), nota: String(m.nota || "") }); } catch { }
    return res.status(503).json({ error: "Fuente oficial no configurada" });
  }
  try {
    const h = { Accept: "application/json" };
    if (process.env.FEED_AUTH_VALUE) h[process.env.FEED_AUTH_HEADER || "Authorization"] = process.env.FEED_AUTH_VALUE;
    const r = await fetch(url, { headers: h, signal: AbortSignal.timeout(8000) });
    if (!r.ok) return res.status(502).json({ error: "Upstream " + r.status });
    const out = adaptar(await r.json());
    res.setHeader("Cache-Control", "public, s-maxage=10, stale-while-revalidate=20");
    return res.status(200).json(out);
  } catch (e) {
    return res.status(502).json({ error: "Upstream no disponible" });
  }
};
