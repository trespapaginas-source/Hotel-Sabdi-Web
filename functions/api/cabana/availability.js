/**
 * Disponibilidad pública de Cabaña ZABDI. La llama worker.js en /api/cabana/availability.
 * Lee el ICS privado desde una variable de entorno y devuelve únicamente fechas
 * ocupadas. Nunca devuelve SUMMARY, DESCRIPTION, huéspedes ni información privada.
 * No crea, modifica ni elimina eventos del calendario de Google.
 */
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
const ZONE = "America/Bogota";

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "private, max-age=60",
      "x-content-type-options": "nosniff",
    },
  });
}

function unfoldICS(text) {
  return text.replace(/\r?\n[ \t]/g, "").split(/\r?\n/);
}

function parseProperty(line) {
  const colon = line.indexOf(":");
  if (colon < 0) return null;
  const left = line.slice(0, colon).split(";");
  const name = left.shift().toUpperCase();
  const params = {};
  for (const part of left) {
    const separator = part.indexOf("=");
    if (separator > 0) params[part.slice(0, separator).toUpperCase()] = part.slice(separator + 1).replace(/^"|"$/g, "");
  }
  return { name, params, value: line.slice(colon + 1).trim() };
}

function dateInBogota(value) {
  if (/^\d{8}$/.test(value)) return `${value.slice(0, 4)}-${value.slice(4, 6)}-${value.slice(6, 8)}`;
  if (/^\d{8}T\d{6}$/.test(value)) return `${value.slice(0, 4)}-${value.slice(4, 6)}-${value.slice(6, 8)}`;
  if (/^\d{8}T\d{6}Z$/i.test(value)) {
    const date = new Date(`${value.slice(0, 4)}-${value.slice(4, 6)}-${value.slice(6, 8)}T${value.slice(9, 11)}:${value.slice(11, 13)}:${value.slice(13, 15)}Z`);
    if (!Number.isFinite(date.getTime())) return null;
    const parts = new Intl.DateTimeFormat("en-CA", { timeZone: ZONE, year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(date);
    const part = Object.fromEntries(parts.map((item) => [item.type, item.value]));
    return `${part.year}-${part.month}-${part.day}`;
  }
  // Para horas con offset explícito, normalizamos al huso horario de la propiedad.
  if (/^\d{8}T\d{6}[+-]\d{4}$/.test(value)) {
    const iso = `${value.slice(0, 4)}-${value.slice(4, 6)}-${value.slice(6, 8)}T${value.slice(9, 11)}:${value.slice(11, 13)}:${value.slice(13, 15)}${value.slice(15, 18)}:${value.slice(18, 20)}`;
    const date = new Date(iso);
    if (!Number.isFinite(date.getTime())) return null;
    const parts = new Intl.DateTimeFormat("en-CA", { timeZone: ZONE, year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(date);
    const part = Object.fromEntries(parts.map((item) => [item.type, item.value]));
    return `${part.year}-${part.month}-${part.day}`;
  }
  return null;
}

function localTimeMinutes(value) {
  const match = value.match(/^\d{8}T(\d{2})(\d{2})(\d{2})(Z|[+-]\d{4})?$/i);
  if (!match) return null;
  if (!match[4]) return Number(match[1]) * 60 + Number(match[2]);
  const normalized = `${value.slice(0, 4)}-${value.slice(4, 6)}-${value.slice(6, 8)}T${match[1]}:${match[2]}:${match[3]}${match[4].toUpperCase() === "Z" ? "Z" : `${match[4].slice(0, 3)}:${match[4].slice(3)}`}`;
  const date = new Date(normalized);
  if (!Number.isFinite(date.getTime())) return null;
  const parts = new Intl.DateTimeFormat("en-GB", { timeZone: ZONE, hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).formatToParts(date);
  const part = Object.fromEntries(parts.map((item) => [item.type, item.value]));
  return Number(part.hour) * 60 + Number(part.minute);
}

function dayAfter(iso) {
  const [year, month, day] = iso.split("-").map(Number);
  const date = new Date(Date.UTC(year, month - 1, day + 1));
  return date.toISOString().slice(0, 10);
}

function collectBusyDates(ics, from, to) {
  const lines = unfoldICS(ics);
  const events = [];
  let current = null;
  for (const line of lines) {
    const upper = line.toUpperCase();
    if (upper === "BEGIN:VEVENT") { current = []; continue; }
    if (upper === "END:VEVENT") { if (current) events.push(current); current = null; continue; }
    if (current) current.push(line);
  }

  const occupied = new Set();
  for (const eventLines of events) {
    const properties = eventLines.map(parseProperty).filter(Boolean);
    const find = (name) => properties.find((item) => item.name === name);
    const status = find("STATUS")?.value?.toUpperCase();
    const transparency = find("TRANSP")?.value?.toUpperCase();
    if (status === "CANCELLED" || transparency === "TRANSPARENT") continue;

    // Fallar de forma segura: sin expandir recurrencias podríamos mostrar falsos días libres.
    if (properties.some((item) => ["RRULE", "RDATE", "EXDATE"].includes(item.name))) {
      const error = new Error("recurrence-not-supported");
      error.code = "recurrence-not-supported";
      throw error;
    }

    const startProp = find("DTSTART");
    if (!startProp) continue;
    const endProp = find("DTEND");
    const start = dateInBogota(startProp.value);
    if (!start) continue;
    const end = endProp ? dateInBogota(endProp.value) : dayAfter(start);
    if (!end) continue;
    // En ICS, el final de eventos de día completo es exclusivo. En eventos por hora,
    // el día final se bloquea si la actividad continúa después de medianoche.
    let endExclusive = end;
    if (endProp && !/^\d{8}$/.test(endProp.value)) {
      const endMinutes = localTimeMinutes(endProp.value);
      // Una estancia que termina el día de salida al mediodía libera esa fecha
      // para una nueva entrada desde las 2:00 p. m. Un pasadía del mismo día
      // sigue bloqueando la jornada completa.
      if (end === start || endMinutes === null || endMinutes > 12 * 60) endExclusive = dayAfter(end);
    }
    let cursor = start;
    let guard = 0;
    while (cursor < endExclusive && guard < 370) {
      if (cursor >= from && cursor < to) occupied.add(cursor);
      cursor = dayAfter(cursor);
      guard += 1;
    }
  }
  return [...occupied].sort();
}

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const from = url.searchParams.get("from");
  const to = url.searchParams.get("to");
  if (!from || !to || !DATE_RE.test(from) || !DATE_RE.test(to) || from >= to) {
    return json({ configured: false, error: "invalid-date-range" }, 400);
  }
  const spanDays = (Date.parse(`${to}T00:00:00Z`) - Date.parse(`${from}T00:00:00Z`)) / 86400000;
  if (!Number.isFinite(spanDays) || spanDays > 550) {
    return json({ configured: false, error: "date-range-too-large" }, 400);
  }
  if (!env.CABANA_ICS_URL) {
    return json({ configured: false, error: "calendar-not-configured" }, 503);
  }
  let feedUrl;
  try {
    feedUrl = new URL(env.CABANA_ICS_URL);
    if (feedUrl.protocol !== "https:") throw new Error("HTTPS required");
  } catch {
    return json({ configured: false, error: "invalid-calendar-url" }, 503);
  }

  try {
    const readFeed = () => fetch(feedUrl.toString(), {
      headers: { accept: "text/calendar,text/plain;q=0.9,*/*;q=0.1" },
      cf: { cacheTtl: 60, cacheEverything: false },
    });
    // Un segundo intento: una falla momentánea no debe dejar el calendario deshabilitado.
    let response = await readFeed().catch(() => null);
    if (!response || response.status >= 500) response = await readFeed();
    if (!response.ok) return json({ configured: false, error: "calendar-source-unavailable" }, 502);
    const ics = await response.text();
    if (!ics.includes("BEGIN:VCALENDAR") || ics.length > 5_000_000) {
      return json({ configured: false, error: "invalid-calendar-feed" }, 502);
    }
    const occupiedDates = collectBusyDates(ics, from, to);
    return json({ configured: true, occupiedDates, source: "google-calendar", refreshedAt: new Date().toISOString() });
  } catch (error) {
    const code = error?.code === "recurrence-not-supported" ? "recurrence-not-supported" : "calendar-read-failed";
    return json({ configured: false, error: code }, 503);
  }
}
