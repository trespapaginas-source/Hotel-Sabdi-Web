/**
 * Punto de entrada del Worker «hotel-sabdi-web» en Cloudflare.
 * Cloudflare sirve los archivos de public/ directamente; este código solo atiende /api/* y los videos
 * (ver run_worker_first en wrangler.jsonc).
 */
import { onRequestGet as disponibilidadCabana } from "./functions/api/cabana/availability.js";

const json = (data, status, headers = {}) => new Response(JSON.stringify(data), {
  status,
  headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-content-type-options": "nosniff", ...headers },
});

/** Entrega los videos por partes (respuesta 206). Cloudflare los manda completos y Safari, en iPhone, no los reproduce así. */
async function video(request, env) {
  const completo = await env.ASSETS.fetch(new Request(request.url));
  if (completo.status !== 200 || !["GET", "HEAD"].includes(request.method)) return completo;
  const headers = new Headers(completo.headers);
  headers.set("accept-ranges", "bytes");
  headers.set("cache-control", "public, max-age=31536000, immutable");
  const sinCuerpo = request.method === "HEAD";
  const rango = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get("range") || "");
  if (!rango || (!rango[1] && !rango[2])) return new Response(sinCuerpo ? null : completo.body, { status: 200, headers });
  const datos = await completo.arrayBuffer();
  const total = datos.byteLength;
  const inicio = rango[1] ? Number(rango[1]) : Math.max(0, total - Number(rango[2]));
  const fin = rango[1] && rango[2] ? Math.min(Number(rango[2]), total - 1) : total - 1;
  if (inicio > fin) return new Response(null, { status: 416, headers: { "content-range": `bytes */${total}` } });
  headers.set("content-range", `bytes ${inicio}-${fin}/${total}`);
  headers.set("content-length", String(fin - inicio + 1));
  return new Response(sinCuerpo ? null : datos.slice(inicio, fin + 1), { status: 206, headers });
}

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname.replace(/\/$/, "") === "/api/cabana/availability") {
      if (request.method !== "GET") return json({ configured: false, error: "method-not-allowed" }, 405, { allow: "GET" });
      return disponibilidadCabana({ request, env });
    }
    if (pathname.startsWith("/api/")) return json({ error: "not-found" }, 404);
    if (pathname.startsWith("/assets/video/")) return video(request, env);
    return env.ASSETS.fetch(request);
  },
};
