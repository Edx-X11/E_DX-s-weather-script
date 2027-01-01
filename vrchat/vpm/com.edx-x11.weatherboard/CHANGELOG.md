# EDX Live Weather Board (VCC package): changes

## 1.0.3
- The board no longer stays on "Refreshing..." after a refresh when My location hadn't worked earlier.
- A place whose time zone isn't known shows no clock, rather than UTC as its local time.

## 1.0.2
- Privacy: the board no longer looks up a player's location when they join. Their area is only looked up (through the location worker, which sees their IP address) when they press **My location**. On join it shows the place in their time zone, worked out from their own clock with nothing sent.

## 1.0.1
- Renamed in VCC from "E_DX Weather Board" to **EDX Live Weather Board**, to match the project's name. The package id (`com.edx-x11.weatherboard`) is the same, so existing projects update normally.
- Author shown as Maddie/Matta (E_DX). Documentation and changelog links now go to the wiki and this file.
- No changes to the board itself.

## 1.0.0
- First VCC release.
