# EDX Assets Menu

After installing the board, Unity's top menu bar gets an **EDX Assets** menu, next to **Window** and **Help**. It's the home for all of E_DX's assets.

```
EDX Assets
├── Weather Board
│   ├── Create Weather Board
│   ├── Rebuild Weather Board Prefab
│   ├── Show Weather Board Prefab
│   ├── Open Weather Data Page
│   └── Reinstall Board Scripts        (VCC installs only)
├── Show EDX Assets Folder
└── Help and Source (GitHub)
```

Plus, in the Hierarchy's right-click menu: **EDX Assets → Weather Board**.

---

## Weather Board items

### Create Weather Board
Adds a board to the open scene, as a linked copy of the prefab:
- **Where it goes:** at the centre of your Scene view, at least at eye height (1.6 m). With no Scene view open, it goes at (0, 1.6, 2).
- **The prefab isn't ready yet?** If UdonSharp is still compiling, it waits and then adds the board. Progress shows in the Console as `[EDX Assets]` lines.
- **Undo** works (Ctrl+Z).

### Rebuild Weather Board Prefab
Rebuilds `EDX Weather Board.prefab` from scratch:
- the 1200 × 840 canvas
- the text and the buttons
- the button wiring
- the VRC Ui Shape

Use it if the prefab was deleted or broken, or after you've changed the builder script. Boards in your scenes update to the rebuilt prefab. Your scene overrides are kept.

### Show Weather Board Prefab
Selects the prefab in the Project window and highlights it, so you can drag it into a scene.

### Open Weather Data Page
Opens the live data status page in your browser. It shows:
- every place's current weather
- when the data was last updated
- the **Add to VCC** button

Handy for checking whether the data is up to date.

### Reinstall Board Scripts
*Only with the VCC package.* Copies the package's board files into `Assets/EDX Assets/Weather Board/` again. Any edited files are backed up to `Backup~` first. VCC normally does this by itself after an update; this is the manual button.

---

## General items

### Show EDX Assets Folder
Selects `Assets/EDX Assets/` in the Project window.

### Help and Source (GitHub)
Opens the project's GitHub page.

---

## Right-click: EDX Assets → Weather Board

The same as **Create Weather Board**, but from the Hierarchy.

---

## Console messages

| Message starts with | Comes from |
|---|---|
| `[EDX Assets]` | the setup tool in the editor (building the prefab, waiting for UdonSharp) and the VCC package installer (`… installed`, `… updated from …`) |
