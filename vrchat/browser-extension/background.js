// Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// The toolbar badge: the temperature of the place picked in the popup, refreshed every 30 minutes,
// coloured like the board's accent bar. Uses the same sources and the same checks as the board.
const api = globalThis.browser ?? globalThis.chrome;

const WORKER = "https://edx-weather.m-simpson-unix.workers.dev/";
const PAGES = "https://edx-x11.github.io/E_DX-s-weather-script/weather.json";
const COLOURS = { clear: "#f0a359", night: "#8c6bc7", cloud: "#9e8c99", rain: "#6694d9", snow: "#e0e6f5", storm: "#c45478", fog: "#b3aba8" };
const ICONS = new Set(["clear", "cloud", "rain", "snow", "storm", "fog"]);
const EVERY_MINUTES = 30;

const clean = (v, max = 40) => (typeof v === "string" ? v.replace(/[\u0000-\u001f\u007f-\u009f​-‏‪-‮⁦-⁩]/g, "").trim().slice(0, max) : "");
const num = (v) => (typeof v === "number" && Number.isFinite(v) && Math.abs(v) < 10000 ? v : null);

async function getJson(url) {
  const stop = new AbortController();
  const timer = setTimeout(() => stop.abort(), 15000);
  try {
    const res = await fetch(url, { cache: "no-store", credentials: "omit", redirect: "error", referrerPolicy: "no-referrer", signal: stop.signal });
    if (!res.ok) throw new Error("HTTP " + res.status);
    const body = await res.text();
    if (body.length > 256 * 1024) throw new Error("reply too large");
    return JSON.parse(body);
  } finally {
    clearTimeout(timer);
  }
}

const place = (c) => (c && typeof c === "object" ? {
  name: clean(c.name) || "Unknown", country: clean(c.country, 3), temp_c: num(c.temp_c), desc: clean(c.desc),
  icon: ICONS.has(c.icon) ? c.icon : "cloud", is_day: c.is_day !== false,
  utc_offset_min: Number.isInteger(c.utc_offset_min) && Math.abs(c.utc_offset_min) <= 900 ? c.utc_offset_min : null,
} : null);

// Firefox asks before "My location" sends anything; other browsers disclose it in their store listing
async function locationAllowed() {
  try {
    if (api.permissions?.contains && typeof browser !== "undefined") {
      return await api.permissions.contains({ data_collection: ["locationInfo"] });
    }
  } catch {
    return true;   // a Firefox without data collection permissions: nothing to ask
  }
  return true;
}

function nearest(cities) {
  const mine = -new Date().getTimezoneOffset();
  let best = 0, bestDiff = Infinity, bestRaw = Infinity;
  cities.forEach((c, i) => {
    if (typeof c.utc_offset_min !== "number") return;
    const raw = Math.abs(c.utc_offset_min - mine); let diff = raw % 1440; if (diff > 720) diff = 1440 - diff;
    // the board's rule: on a tie, the same day wins (Auckland for New Zealand, not Pago Pago)
    if (diff < bestDiff || (diff === bestDiff && raw < bestRaw)) { best = i; bestDiff = diff; bestRaw = raw; }
  });
  return best;
}

let newest = 0;
async function update() {
  const turn = ++newest;   // a slow answer for the last place mustn't replace the one picked since
  const { sel = "me", fahrenheit = false, badge = true } = await api.storage.local.get(["sel", "fahrenheit", "badge"]);
  if (!badge) {
    await api.action.setBadgeText({ text: "" });
    await api.action.setTitle({ title: "EDX Live Weather" });
    return;
  }
  let c = null;
  if (sel === "me" && await locationAllowed()) {
    try { const d = await getJson(WORKER); c = place(Array.isArray(d.cities) ? d.cities[0] : null); } catch {}
  }
  if (!c) {
    try {
      const d = await getJson(PAGES);
      const cities = Array.isArray(d.cities) ? d.cities.slice(0, 48).map(place).filter(Boolean) : [];
      if (cities.length) c = cities[Number.isInteger(sel) && sel >= 0 && sel < Math.min(6, cities.length) ? sel : nearest(cities)];
    } catch {}
  }
  if (turn !== newest) return;
  if (!c || typeof c.temp_c !== "number") {
    await api.action.setBadgeText({ text: "" });
    await api.action.setTitle({ title: "EDX Live Weather: can't reach the weather services right now" });
    return;
  }
  const t = Math.round(fahrenheit ? c.temp_c * 9 / 5 + 32 : c.temp_c);
  const colour = c.icon === "clear" && !c.is_day ? COLOURS.night : COLOURS[c.icon] || COLOURS.cloud;
  await api.action.setBadgeText({ text: `${t}°` });
  await api.action.setBadgeBackgroundColor({ color: colour });
  if (api.action.setBadgeTextColor) {
    await api.action.setBadgeTextColor({ color: ["snow", "fog", "cloud", "clear"].includes(c.icon) && colour !== COLOURS.night ? "#160c12" : "#fff4f6" });
  }
  await api.action.setTitle({ title: `EDX Live Weather: ${c.name}${c.country ? ", " + c.country : ""}, ${t}°${c.desc ? ", " + c.desc : ""}` });
}

function schedule() {
  api.alarms.create("refresh", { periodInMinutes: EVERY_MINUTES, delayInMinutes: EVERY_MINUTES });
}

api.runtime.onInstalled.addListener(() => { schedule(); update(); });
api.runtime.onStartup.addListener(() => { schedule(); update(); });
api.alarms.onAlarm.addListener((a) => { if (a.name === "refresh") update(); });
api.runtime.onMessage.addListener((m) => { if (m && m.type === "update") update(); });
