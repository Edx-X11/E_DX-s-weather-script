# Places and Time Zones

The 48 places, why they were chosen, how the time-zone fallback works, and how to change the list.

---

## The list: `vrchat/cities.txt`

One place per line, written `City` or `City,CountryCode`. Lines starting with `#` are comments, and blank lines are skipped. At most **48** places are used.

### The 6 buttons (the first 6 lines)

| Button | Place |
|---|---|
| 1 | **Glasgow, GB**: E_DX's home, and first on purpose |
| 2 | London, GB |
| 3 | New York, US |
| 4 | Tokyo, JP |
| 5 | Sydney, AU |
| 6 | Los Angeles, US |

### The other 42: every time zone

The rest are ordered **west to east** around the world, so that every time zone people actually use has a place:

> Pago Pago · Honolulu · Anchorage · Denver · Chicago · Mexico City · Bogotá · Halifax · Caracas · St. John's · São Paulo · Buenos Aires · Nuuk · Ponta Delgada · Praia · Accra · Berlin · Lagos · Athens · Cairo · Johannesburg · Istanbul · Moscow · Nairobi · Tehran · Dubai · Kabul · Karachi · Mumbai · Kathmandu · Dhaka · Yangon · Bangkok · Jakarta · Singapore · Perth · Seoul · Darwin · Brisbane · Adelaide · Suva · Auckland

The half- and quarter-hour zones are covered too: St. John's (−3:30), Tehran (+3:30), Kabul (+4:30), Mumbai (+5:30), Kathmandu (+5:45), Yangon (+6:30), Darwin and Adelaide (+9:30). **The biggest gap between a real time zone and its nearest place is 30 minutes.**

---

## The time-zone fallback

When "My location" can't be used, the board shows **the place whose clock matches the player's**:
- in VRChat, a player with **Allow Untrusted URLs** off
- while the location request is still loading
- if the Worker is down
- or if **Location Url** is cleared on the board

1. **The player's offset:** the board reads it from the device, by comparing local time to UTC. It never leaves the device.
2. **Each place's offset:** read from `utc_offset_min` in the data (updated every 30 minutes, so daylight saving changes are followed).
3. **The match:** the board picks the place with the **smallest difference**.
4. **Ties:** if two places are equally close, the one **earlier in the list** wins. That's why Glasgow, first in the list, wins over London for UTC+0 in winter.

**Examples:**

| Player's clock | Shows |
|---|---|
| UK in winter (UTC+0) | Glasgow |
| UK in summer (UTC+1) | Glasgow (its offset follows British Summer Time, so it's UTC+1 too) |
| US Eastern (UTC−5) | New York |
| India (UTC+5:30) | Mumbai |
| Nepal (UTC+5:45) | Kathmandu |

It's a clock match, not a location: someone in Spain (UTC+1) sees whichever place matches UTC+1 that day. To show **their own town**, the player needs "My location" ([For VRChat Players](For-VRChat-Players)).

---

## Changing the places

You can do this on your own copy ([Running Your Own Copy](Running-Your-Own-Copy)):

1. Edit **`vrchat/cities.txt`**:
   ```
   # my buttons
   Edinburgh,GB
   Dublin,IE
   Reykjavik,IS
   ...
   ```
2. **Add the country code** when a name exists in several countries: `Perth,AU`, not `Perth`, which might find Perth in Scotland.
3. **Keep the first 6 short.** They're button labels. "Rio de Janeiro" fits, but very long names are cut.
4. **Keep time-zone coverage** if you shorten the list, or players in uncovered zones get a far-off place.
5. Push the change. The data workflow runs, and the buttons update everywhere within a few minutes. **You don't need to re-upload your world:** button labels come from the data.

**A place is missing from the board?** The workflow log shows `skipped: <place>` when the geocoder can't find it. Add or fix the country code.
