// Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// E_DX Weather Board: "your location" worker (Cloudflare Workers, free plan).
//
// A VRChat world loads this URL when a player joins. Cloudflare already knows
// roughly where each request comes from (request.cf: city, latitude, longitude),
// so the worker fetches that area's weather from Open-Meteo and returns it in the
// same format as weather.json, with one place in it.
//
// Privacy: nothing is stored or logged here (observability is off in
// wrangler.toml), and the player's IP is never sent on to Open-Meteo.
// Answers are cached per ~11 km square for 15 minutes, so players in the same
// area share one Open-Meteo call.

const CACHE_SECONDS = 15 * 60;

const WMO = {
  0: ["Clear sky", "clear"], 1: ["Mostly clear", "clear"], 2: ["Partly cloudy", "cloud"], 3: ["Overcast", "cloud"],
  45: ["Fog", "fog"], 48: ["Freezing fog", "fog"],
  51: ["Light drizzle", "rain"], 53: ["Drizzle", "rain"], 55: ["Heavy drizzle", "rain"],
  56: ["Freezing drizzle", "rain"], 57: ["Freezing drizzle", "rain"],
  61: ["Light rain", "rain"], 63: ["Rain", "rain"], 65: ["Heavy rain", "rain"],
  66: ["Freezing rain", "rain"], 67: ["Freezing rain", "rain"],
  71: ["Light snow", "snow"], 73: ["Snow", "snow"], 75: ["Heavy snow", "snow"], 77: ["Snow grains", "snow"],
  80: ["Light showers", "rain"], 81: ["Showers", "rain"], 82: ["Violent showers", "rain"],
  85: ["Snow showers", "snow"], 86: ["Heavy snow showers", "snow"],
  95: ["Thunderstorm", "storm"], 96: ["Thunderstorm, hail", "storm"], 97: ["Heavy thunderstorm", "storm"],
  99: ["Thunderstorm, hail", "storm"],
};
const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",          // per-player answer: no shared caching downstream
      "access-control-allow-origin": "*",
      "x-content-type-options": "nosniff",
    },
  });
}

const r1 = (x) => (x === null || x === undefined ? null : Math.round(x * 10) / 10);

async function weatherFor(lat, lon) {
  const url = new URL("https://api.open-meteo.com/v1/forecast");
  url.search = new URLSearchParams({
    latitude: lat.toFixed(2), longitude: lon.toFixed(2),
    current: "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code,is_day",
    daily: "weather_code,temperature_2m_max,temperature_2m_min",
    forecast_days: "4", timezone: "auto",
  }).toString();
  const res = await fetch(url, { headers: { "user-agent": "EDX-weather-board-worker/1.0" } });
  if (!res.ok) throw new Error("Open-Meteo HTTP " + res.status);
  return res.json();
}

export default {
  async fetch(request, env, ctx) {
    // Read-only: anything other than GET/HEAD is refused
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response(null, { status: 405, headers: { allow: "GET, HEAD" } });
    }
    const cf = request.cf || {};
    const lat = parseFloat(cf.latitude);
    const lon = parseFloat(cf.longitude);
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
      return json({ error: "location unknown" }, 503);
    }

    // Cache weather per ~0.1 degree square (the player's own position isn't in the key)
    const cell = `${(Math.round(lat * 10) / 10).toFixed(1)},${(Math.round(lon * 10) / 10).toFixed(1)}`;
    const cacheKey = new Request("https://edx-weather.cache/" + cell);
    const cache = caches.default;
    let om;
    const hit = await cache.match(cacheKey);
    if (hit) {
      om = await hit.json();
    } else {
      try {
        om = await weatherFor(lat, lon);
      } catch (e) {
        return json({ error: "weather service unavailable" }, 502);
      }
      ctx.waitUntil(cache.put(cacheKey, new Response(JSON.stringify(om), {
        headers: { "content-type": "application/json", "cache-control": `max-age=${CACHE_SECONDS}` },
      })));
    }

    const cur = om.current || {};
    const daily = om.daily || {};
    const [desc, icon] = WMO[cur.weather_code] || ["Unknown", "cloud"];
    const city = {
      name: cf.city || cf.region || cf.country || "Your area",
      country: cf.country || "",
      temp_c: r1(cur.temperature_2m),
      feels_c: r1(cur.apparent_temperature),
      humidity: Math.round(cur.relative_humidity_2m || 0),
      wind_kph: r1(cur.wind_speed_10m),
      desc, icon,
      is_day: cur.is_day !== 0,
      local_time: cur.time || "",
      utc_offset_min: Math.round((om.utc_offset_seconds || 0) / 60),
      high_c: r1((daily.temperature_2m_max || [])[0]),
      low_c: r1((daily.temperature_2m_min || [])[0]),
      forecast: [],
    };
    const times = daily.time || [];
    for (let i = 1; i < Math.min(times.length, 4); i++) {
      const [d, ic] = WMO[(daily.weather_code || [])[i]] || ["Unknown", "cloud"];
      city.forecast.push({
        day: DAYS[new Date(times[i] + "T12:00:00Z").getUTCDay()],
        desc: d, icon: ic,
        high_c: r1((daily.temperature_2m_max || [])[i]), low_c: r1((daily.temperature_2m_min || [])[i]),
      });
    }

    const now = new Date();
    const pad = (n) => String(n).padStart(2, "0");
    const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    return json({
      version: 1,
      updated: `${pad(now.getUTCDate())} ${months[now.getUTCMonth()]} ${pad(now.getUTCHours())}:${pad(now.getUTCMinutes())} UTC`,
      updated_unix: Math.floor(now.getTime() / 1000),
      source: "Weather data by Open-Meteo.com",   // CC BY 4.0 credit, shown next to the data
      precise: true,
      cities: [city],
    });
  },
};
