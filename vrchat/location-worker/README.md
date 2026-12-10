# "My location" worker (Cloudflare, free)

This gives the VRChat weather board each player's **own area**, not just the place in their time zone.

When a player joins, their game loads this Worker's URL. Cloudflare already knows roughly where each request comes from (city, latitude and longitude, worked out from the IP address). The Worker fetches the weather for that spot from Open-Meteo and sends it back to the board.

- **Who it works for:** only players who have **Allow Untrusted URLs** on (VRChat Settings → Comfort & Safety). That's because `workers.dev` isn't on VRChat's trusted list. Everyone else sees the place in their time zone, plus a message on the board telling them how to turn the setting on.
- **Accuracy:** usually the right town or region. Players on a VPN show up wherever their VPN is.
- **Privacy:** the Worker stores nothing, and the player's IP is never passed on to Open-Meteo. Turn off request logs (step 5); then you, the owner, can't see players' IP addresses or locations either. Your dashboard only shows totals such as request counts. Cloudflare's live "watch requests" debugging tool exists for owners; don't use it on a public Worker. The board shows players a line saying where "My location" came from.
- **Cost:** free. The Workers free plan allows 100,000 requests a day. Answers are cached per ~11 km area for 15 minutes, so players near each other share one Open-Meteo call, which keeps you inside Open-Meteo's free limit too.

## Set it up (about 10 minutes, no coding)

### 1. Make a Cloudflare account
1. Go to https://dash.cloudflare.com/sign-up and sign up with your email and a password.
2. Click the link in the verification email Cloudflare sends you.
3. You don't need a website or domain. Skip any "add a site" prompts.

### 2. Create the Worker
1. In the dashboard, open **Workers & Pages** (left sidebar; it can also appear under **Compute**).
2. Click **Create** (or **Create application**), then **Create Worker**.
3. The first time, Cloudflare asks you to pick a **workers.dev subdomain**, for example `edx`. Your Worker's address will end in `<subdomain>.workers.dev`.
4. Name the Worker `edx-weather` and click **Deploy**. It deploys a "Hello World" example.

### 3. Paste in the real code
1. Click **Edit code**.
2. Delete everything in the editor, then paste the whole of [`worker.js`](worker.js).
3. Click **Deploy** (top right).

### 4. Test it
Open your Worker's URL in a browser, for example `https://edx-weather.edx.workers.dev/`. You should see JSON with your own town's weather in it.

### 5. Turn off request logs
In the Worker, go to **Settings → Observability** and make sure **Workers Logs** is **off**.

### 6. Connect the board
1. In Unity, select the weather board.
2. Paste the Worker URL into **Location Url** on the EDXWeatherBoard component.
3. Re-upload the world.

## Command-line alternative

If you have Node.js:

```bash
cd vrchat/location-worker
npx wrangler login
npx wrangler deploy
```

`wrangler.toml` already turns logs off.
