# For VRChat Players

You're in a world with an **EDX Live Weather** board. Here's what it does and how to get the most from it.

---

## Using the board

Point at the board with your laser (VR) or look at it and click (desktop).

| Button | Does |
|---|---|
| **Glasgow, London, New York, Tokyo, Sydney, Los Angeles** | Shows that place |
| **My location** | Shows the weather where you are |
| **Refresh** | Loads the newest data (it refreshes by itself every 15 minutes too) |
| **°C / °F** | Switches units: °F also switches wind to mph |

**Only you see your choices.** Every player picks their own place and units, and nobody else's board changes. You can't mess up anyone else's view, and they can't change yours.

The board shows:
- the temperature and feels-like temperature
- humidity, wind, and today's high and low
- the place's **local time**
- a 3-day forecast

The colours follow the weather: orange for sun, purple for a clear night, blue for rain, red for storms, white for snow, grey for fog.

---

## "My location" and Allow Untrusted URLs

VRChat protects you by only letting worlds load text from a list of **trusted** websites. The weather list is on GitHub Pages, which is trusted, so the 6 place buttons always work.

Finding **your own** area needs a small helper service (on Cloudflare) that isn't on VRChat's trusted list. So:

| Your VRChat setting | What "My location" shows |
|---|---|
| **Allow Untrusted URLs: off** (VRChat's default) | The place in the list whose **time zone matches your clock**. The board also shows a short tip about the setting. |
| **Allow Untrusted URLs: on** | **Your own town or region.** A small line under the button says it came from your IP address. |

### Turning it on

1. Open your **Main Menu**.
2. Go to **Settings → Comfort & Safety**.
3. Turn on **Allow Untrusted URLs**.
4. Back at the board, press **My location**.

The setting affects every world you visit, so only turn it on if you're comfortable with that. The board works fine without it: you just get your time zone's place instead of your exact area.

---

## Is this tracking me?

No.
- **What it uses:** your approximate area is worked out from your IP address, the same way any website can. It's roughly city level, and it's often wrong on a VPN or mobile data.
- **What it doesn't do:**
  - **Nothing is stored.** The helper keeps no logs and no data.
  - **E_DX, who made it, can't see your IP address or location either.** Only total request counts. [Details](My-Location-Worker#privacy-no-data-is-stored-and-e_dx-cant-see-who-you-are)
  - Nothing is shared with the world creator or other players.
  - Your IP address is never passed on to the weather service.
- **Without Allow Untrusted URLs,** your location isn't requested at all. Only your clock's time zone is used, and that never leaves your game.

Full details: [Security and Privacy](Security-and-Privacy).

---

## Something looks wrong?

| You see | Why |
|---|---|
| **"Couldn't load weather… Retrying in a minute."** | Your connection, or GitHub, had a hiccup. It retries by itself. |
| **"Couldn't refresh… Showing the last data."** | Same, but you still see the last weather it got. |
| **My location shows a different town** | IP-based location is approximate. A VPN or mobile network can put you somewhere else. |
| **"For your exact area, turn on Allow Untrusted URLs…"** | See [above](#turning-it-on). |
| **"Still finding your location"** | Give it a few seconds. |

More in [Troubleshooting](Troubleshooting).
