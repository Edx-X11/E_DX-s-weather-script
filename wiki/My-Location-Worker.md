# My Location Worker

The tiny Cloudflare Worker behind the **My location** button: what it does, what it keeps (nothing), and how to run your own.

**E_DX's Worker:** `https://edx-weather.m-simpson-unix.workers.dev/`
**Code:** [`vrchat/location-worker/worker.js`](https://github.com/Edx-X11/E_DX-s-weather-script/blob/main/vrchat/location-worker/worker.js)

---

## What it does

1. **Cloudflare works out the visitor's rough area:** city, latitude and longitude from the IP address, for every request it handles (`request.cf`).
2. **The Worker rounds the position** to a ~11 km square (0.1°).
3. **Cache check:** if it already has that square's weather from the last **15 minutes**, it uses it.
4. **Otherwise it asks Open-Meteo** for that square's weather. Only the rounded coordinates are sent; **the IP address is never passed on.**
5. **It replies** in the same format as `weather.json`, with one place in it ([details](Weather-Data-Format#the-my-location-reply)).

**What it accepts:** only `GET` and `HEAD` requests (anything else gets `405`).

**Reply headers:**
- `no-store`, so the reply isn't cached between players downstream
- `nosniff`
- `Access-Control-Allow-Origin: *`, so the Windows app can read it

## Privacy: no data is stored, and E_DX can't see who you are

**The Worker stores nothing.** It has no database, no storage and no logging code. After it sends its reply, nothing about your request is left behind.

**E_DX, the developer, can't see your IP address or location:**
- **No logs, ever.** Workers Logs are turned off in the Worker's Cloudflare settings (and in `wrangler.toml`), so there's no record of requests to look back at, now or later.
- **The dashboard only shows totals.** Cloudflare gives every Worker owner counts such as the number of requests and errors. Those say *how many*, never *who* or *where from*.
- **One honest caveat:** Cloudflare offers Worker owners a debugging tool that shows requests live, while they're happening. Nothing from it is saved. E_DX doesn't use it on this Worker, and with logs off there's nothing to watch afterwards.
- **Cached answers belong to an area, not a person.** They're keyed by a ~11 km square and kept for 15 minutes.

**Who else sees what:**

| Who | Sees |
|---|---|
| **Cloudflare** | your IP address, as it does for any website it serves. That's how it works out your rough area. Covered by [Cloudflare's privacy policy](https://www.cloudflare.com/privacypolicy/). |
| **Open-Meteo** | only the rounded coordinates of a ~11 km square. **Never your IP.** |
| **E_DX** | totals only, as above |
| **The world creator / other players** | nothing. "My location" is only shown on your own screen. |

**Check it yourself:** the Worker's code is [open source](https://github.com/Edx-X11/E_DX-s-weather-script/blob/main/vrchat/location-worker/worker.js). You have to trust that the deployed Worker runs that code. If you'd rather not rely on anyone, [run your own](#run-your-own-about-10-minutes-free-no-coding) or clear **Location Url** on your board.

## Who can use it in VRChat

`workers.dev` isn't on VRChat's trusted list, so it only works for players with **Allow Untrusted URLs** on. Everyone else gets the [time-zone fallback](Places-and-Time-Zones#the-time-zone-fallback). The desktop and terminal apps can always use it.

---

## Run your own (about 10 minutes, free, no coding)

### 1. Make a Cloudflare account
1. Go to [dash.cloudflare.com/sign-up](https://dash.cloudflare.com/sign-up) and sign up with an email and a password.
2. Click the link in the verification email.
3. **You don't need a website or domain.** Skip any "add a site" prompts.

### 2. Create the Worker
1. In the dashboard, open **Workers & Pages** (left sidebar; sometimes under **Compute**).
2. Click **Create** (or **Create application**) → **Create Worker**.
3. **First time only:** pick a **workers.dev subdomain**, like `yourname`. Your Worker's address will be `https://<worker-name>.<subdomain>.workers.dev/`.
4. Name it, for example `edx-weather`, and click **Deploy**. This deploys a "Hello World" example; that's expected.

### 3. Paste in the real code
1. Click **Edit code**.
2. Select everything in the editor and delete it.
3. Paste the whole of [`worker.js`](https://github.com/Edx-X11/E_DX-s-weather-script/blob/main/vrchat/location-worker/worker.js).
4. Click **Deploy** (top right).

### 4. Test it
Open your Worker's address in a browser. You should see JSON with your area's weather and `"precise": true`. On a VPN it shows the VPN's location.

### 5. Turn off logs
In the Worker's **Settings → Observability**, make sure **Workers Logs** is **off**. Each request carries a player's IP address, so don't keep them.

### 6. Point your boards at it
- **Unity board:** set **Location Url** to your Worker's address, then re-upload the world.
- **Windows and terminal apps:** change `WORKER` (and the CSP in the desktop page). See [Running Your Own Copy](Running-Your-Own-Copy).

### Prefer the command line?
```bash
cd vrchat/location-worker
npx wrangler login
npx wrangler deploy
```
`wrangler.toml` is already set up, with logs off.

---

## Limits and cost

| | Free plan | Typical use |
|---|---|---|
| Worker requests | 100,000 a day | one each time a player presses My location (with untrusted URLs on) |
| Open-Meteo calls | 10,000 a day (non-commercial) | one per ~11 km square per 15 min |

**If the Worker fails:** boards fall back to the time-zone match. Nothing breaks.

## Updating your Worker

When `worker.js` changes in a new release, open your Worker → **Edit code**, paste the new version, then **Deploy**. Your address stays the same.
