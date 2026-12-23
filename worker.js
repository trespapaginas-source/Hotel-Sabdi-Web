/**
 * Punto de entrada del Worker «hotel-sabdi-web» en Cloudflare.
 * Cloudflare sirve los archivos de public/ directamente; este código solo atiende /api/*
 * (ver run_worker_first en wrangler.jsonc).
 */
import { onRequestGet as disponibilidadCabana } from "./functions/api/cabana/availability.js";

const json = (data, status, headers = {}) => new Response(JSON.stringify(data), {
  status,
  headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-content-type-options": "nosniff", ...headers },
});

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname.replace(/\/$/, "") === "/api/cabana/availability") {
      if (request.method !== "GET") return json({ configured: false, error: "method-not-allowed" }, 405, { allow: "GET" });
      return disponibilidadCabana({ request, env });
    }
    if (pathname.startsWith("/api/")) return json({ error: "not-found" }, 404);
    return env.ASSETS.fetch(request);
  },
};
