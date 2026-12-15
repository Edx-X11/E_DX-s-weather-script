# Board Settings

Every setting on the board, as it appears in Unity's Inspector.

To see them, select the board in your scene, then find the **EDXWeatherBoard** component (UdonSharp shows it with the script's name). Changes you make here are saved with your scene and survive prefab updates.

---

## Data

| Setting | Default | What it does |
|---|---|---|
| **Weather Url** | `https://edx-x11.github.io/E_DX-s-weather-script/weather.json` | Where the board loads the 48 places from. It's on GitHub Pages, which VRChat trusts, so every player can load it with default settings. Change it only if you [run your own copy](Running-Your-Own-Copy). |
| **Refresh Minutes** | **15** (range 5–120) | How often each player's board reloads the data. The file only changes every 30 minutes, so lower values just waste requests. |
| **Location Url** | `https://edx-weather.m-simpson-unix.workers.dev/` | The [My Location Worker](My-Location-Worker). **Clear it** to turn "My location" off completely: the board then always uses the [time-zone match](Places-and-Time-Zones#the-time-zone-fallback). |
| **Start Near Me** | **on** | **On:** when a player joins, the board opens on the place in their time zone, worked out from their own clock (nothing is sent anywhere). Their exact area is only looked up when they press **My location**. **Off:** it opens on the first place button (Glasgow). |
| **Use Fahrenheit** | **off** | The units the board starts in. Each player can switch with the **°C/°F** button. It's their own choice and isn't synced. |

**Why can't the URLs be changed while the world runs?** VRChat only lets worlds load URLs that were set before upload (the `VRCUrl` type). That's a VRChat safety rule, so a world can't build web addresses on the fly.

---

## Main display

These link the script to the board's text and images. **The setup tool fills them in. Leave them alone** unless you're building your own board layout.

| Field | Shows |
|---|---|
| Place Text | the place name and country, like "Glasgow, GB" |
| Temp Text | the big temperature |
| Desc Text | the weather description |
| Details Text | feels-like, humidity and wind |
| High Low Text | today's high and low |
| Clock Text | "Local time 14:05" for the shown place |
| Updated Text | when the data was made, and the data credit |
| Status Text | messages such as "Loading weather..." or the Allow Untrusted URLs tip |
| Units Button Text | the text on the °C/°F button |
| Location Note Text | the small line under "My location" saying where the location came from |
| Accent Bar | the coloured bar that follows the weather |

## Forecast (3 days)

Arrays of 3, one per day: **Forecast Day Texts** (Mon, Tue…), **Forecast Temp Texts** (high / low), **Forecast Desc Texts**, **Forecast Accents** (the coloured strip on each day).

## Place buttons

Arrays of 6, one per button. **City Buttons** (the button objects), **City Button Texts** (their labels) and **City Button Images** (their backgrounds, which highlight the selected place).

The **labels come from the data**: they're the first 6 places in [`cities.txt`](Places-and-Time-Zones). Rename a place there and the button follows. You don't edit the board.

---

## Colours (Blood Moon)

The board's accent colour follows the weather. Each weather type has its own colour:

| Setting | Used for | Default |
|---|---|---|
| **Clear Color** | clear sky, daytime | warm orange |
| **Night Color** | clear sky at night | soft purple |
| **Cloud Color** | partly cloudy, overcast | dusty mauve |
| **Rain Color** | drizzle, rain, showers | blue |
| **Snow Color** | snow, snow grains, snow showers | icy white |
| **Storm Color** | thunderstorms, hail | blood red |
| **Fog Color** | fog, freezing fog | grey |
| **Button Color** | place buttons, normally | dark wine |
| **Button Selected Color** | the selected place's button | rose |

Change any of them per board. The panel backgrounds and text colours are part of the prefab's layout; change those on the board's child objects in your scene.

The full list of which weather goes to which colour is on [Weather Data Format](Weather-Data-Format#weather-types-icon).

---

## The board's buttons (for custom layouts)

If you build your own layout, wire your buttons' **On Click** to the board's UdonBehaviour → **SendCustomEvent** with one of these names:

| Event | Does |
|---|---|
| `_SelectCity0` … `_SelectCity5` | shows place button 1–6 |
| `_NearMe` | My location |
| `_ToggleUnits` | switches °C / °F |
| `_RefreshButton` | reloads now (ignores presses a few seconds apart) |

The names start with `_` on purpose: in UdonSharp, that stops other players triggering them over the network. Only the local player's own clicks run them.

---

## Things that aren't settings (on purpose)

- **No syncing:** each player picks their own place and units. Nothing goes over the network, there's nothing to break for late joiners, and it can't be abused in public instances.
- **No API keys:** a world's files can be read by anyone, so the board never holds secrets. The weather is fetched by GitHub, not by the world. See [How It Works](How-It-Works).
