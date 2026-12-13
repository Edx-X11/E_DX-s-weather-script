# VRChat World Setup

Everything about putting the weather board in your VRChat world: requirements, three ways to install, adding the board, testing, uploading, updating and removing.

> **Short version:** click **[Add to VCC](https://edx-x11.github.io/E_DX-s-weather-script/)**, add **EDX Live Weather Board** to your world project, open it in Unity, and drag `EDX Weather Board.prefab` into your scene.

---

## Requirements

| What | Version | Why |
|---|---|---|
| **Unity** | **2022.3.22f1** exactly | The editor version VRChat supports for creators. **Don't upgrade a world project to Unity 6.** The VRChat app itself runs on Unity 6, but creators must still build with 2022.3.22f1. Check VRChat's [current Unity version page](https://creators.vrchat.com/sdk/upgrade/current-unity-version/) before a new setup. |
| **VRChat Worlds SDK** (`com.vrchat.worlds`) | **3.10.4 or newer**, tested with 3.10.6 | 3.10.4 is the first SDK where a script can pass itself straight to VRChat's web loader. The board relies on that. |
| **UdonSharp** | comes inside the Worlds SDK | Nothing extra to install |
| **A project manager** | [VRChat Creator Companion (VCC)](https://vrchat.com/home/download) or [ALCOM](https://vrc-get.anatawa12.com/en/alcom/) | Installs the right Unity, the SDK, and this board |
| **Other packages** | none | The board uses only Unity UI and the SDK. No VRCFury, no Poiyomi, nothing else. |

**Avatar projects won't work.** The board is a world asset, so it needs a **World** project.

---

## Way 1: Install with VCC (recommended)

The board is a VPM package called `com.edx-x11.weatherboard`. VCC and ALCOM install and update it like any official VRChat package.

### 1. Add the E_DX listing (once per PC)

Do **one** of these:

- **The button:** with VCC (or ALCOM) open, visit **[edx-x11.github.io/E_DX-s-weather-script](https://edx-x11.github.io/E_DX-s-weather-script/)** and click **Add to VCC**. Your browser asks whether to open the Creator Companion: allow it. VCC then shows the listing's details. Click **I Understand, Add Repository**.
- **By hand:** in VCC, go to **Settings → Packages → Add Repository**, paste the URL below, click **Add**, then **I Understand, Add Repository**:
  ```
  https://edx-x11.github.io/E_DX-s-weather-script/vpm.json
  ```

You'll now see **E_DX Packages** in your list of community repositories. Leave it ticked.

### 2. Pick a world project

- **New:** VCC → **Create New Project** → **World** template → name it → **Create Project**.
- **Existing:** open its **Manage Project** page.

Make sure **VRChat SDK - Worlds** is **3.10.4 or newer**. If it's older, click the green arrow next to it to update.

### 3. Add the package

On **Manage Project**, find **EDX Live Weather Board** and click the **+** button. If needed, VCC also adds or updates the Worlds SDK.

### 4. Open the project

Click **Open Project**. When Unity finishes loading:
- the package copies the board's files into **`Assets/EDX Assets/Weather Board/`**
- the Console shows a line starting **`[EDX Assets]`** that says the files were **installed**
- a new **EDX Assets** menu appears in Unity's top bar, next to **Window** and **Help**

**Why does a package copy files into Assets?** UdonSharp compiles scripts under `Assets/` without any extra setup. Scripts inside a package would need their own UdonSharp assembly files, which is more that can go wrong. The copied files keep the same IDs as the `.unitypackage`, so all three install methods are interchangeable.

Now go to [Add the board to your scene](#add-the-board-to-your-scene).

---

## Way 2: Install with the .unitypackage

Use this if you don't use VCC packages.

1. Download **`EDX-WeatherBoard.unitypackage`** from the [latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest).
2. Open your **World** project in Unity. The Worlds SDK must be 3.10.4 or newer.
3. Double-click the `.unitypackage`, or drag it into the **Project** window.
4. In the **Import Unity Package** window, leave everything ticked and click **Import**.
5. Check that **`Assets/EDX Assets/Weather Board/`** now exists.

**Nothing appeared?** You may have imported an old copy from somewhere else, or Unity's importer had a problem. Use Way 3.

---

## Way 3: Drag the folder in (always works)

This skips Unity's package importer completely.

1. Download **`EDX-Assets-folder.zip`** from the [latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest).
2. Unzip it. You get a folder called **`EDX Assets`**.
3. With your project open in Unity, drag that **`EDX Assets`** folder from File Explorer onto **Assets** in the Project window.
4. Check that **`Assets/EDX Assets/Weather Board/`** now exists.

---

## What's in the folder

```
Assets/EDX Assets/
└── Weather Board/
    ├── EDXWeatherBoard.cs          the board's Udon script (UdonSharp)
    ├── EDXWeatherBoard.asset       its compiled Udon program
    ├── EDX Weather Board.prefab    the ready-made board
    ├── README.md
    └── Editor/
        └── EDXWeatherBoardBuilder.cs   the EDX Assets menu and the prefab builder
```

The `Editor` folder is editor-only and isn't uploaded with your world.

---

## Wait for UdonSharp

The first time, Unity compiles the scripts and UdonSharp compiles the board's Udon program. That can take up to a minute on a big project.

The setup tool checks the board on its own:
- **If the program asset or prefab is missing, out of date or not compiled yet,** it waits for UdonSharp, nudges it if needed (up to 3 times) and rebuilds the prefab.
- **Progress shows in the Console** as lines starting with `[EDX Assets]`.
- **If UdonSharp still hasn't finished after 90 seconds,** you get a warning with the manual fix: select `EDXWeatherBoard.asset` and click **Compile All UdonSharp Programs** in the Inspector.

---

## Add the board to your scene

Any of these gives you the same result:

| How | Steps |
|---|---|
| **Drag the prefab** | Drag **`EDX Weather Board.prefab`** from the Project window into the Scene or Hierarchy. |
| **The menu** | **EDX Assets → Weather Board → Create Weather Board** |
| **Right-click** | Right-click in the Hierarchy → **EDX Assets → Weather Board** |

The menu methods put the board **at the centre of your Scene view** (at least at eye height), so look where you want it first.

All three make a **linked prefab copy** (its name is blue in the Hierarchy). When a later version updates the prefab, every board in your scenes gets the update.

### Place it

- **Size:** 1.8 m wide × 1.2 m tall.
- **Move and rotate it** like any object. The **front** is the side players see. The blue **+Z arrow** (the back) should point away from players.
- **Resize it** by scaling the whole board object evenly (for example 1.5, 1.5, 1.5). Don't scale only the canvas inside it.
- **Keep it on the Default layer.** VRChat only lets players click UI on certain layers, and the setup tool already set it up correctly. Moving it to the **UI** layer stops the buttons working.
- **Keep its VRC Ui Shape component.** That's what lets players point at it and click.

You can have **more than one board** in a world. Each one works on its own.

---

## Test it

### In the editor (ClientSim)

Press **Play**. ClientSim comes with the SDK and simulates VRChat in the editor.

- **Within a few seconds:** the board loads the live weather and opens on **My location**, or on the place in your time zone.
- **To click buttons:** walk up to the board, point at a button and click.

**Editor differences:** "My location" always works in the editor, because the editor doesn't have VRChat's untrusted-URL setting.

### In VRChat

**VRChat SDK → Show Control Panel → Builder → Build & Test**. This opens your world in the real VRChat client.

Things to check:
- The board loads and the buttons work.
- With **Allow Untrusted URLs off**, the board shows your time zone's place and a message about the setting.
- With it **on**, **My location** shows your area.

---

## Upload

Upload as normal from **VRChat SDK → Show Control Panel → Builder → Build and Upload**. The board adds nothing special:
- no extra permissions
- it works in every instance type, including public
- there's no syncing, so it adds no network load

---

## Update the board

**VCC users:** open **Manage Project**. If a new **EDX Live Weather Board** version is listed, click its update arrow, then open the project.
- The new scripts are copied in automatically.
- If you'd edited the board's own scripts, your versions are first backed up to `Assets/EDX Assets/Weather Board/Backup~/`. Folders ending in `~` are hidden from Unity.
- If the new version changes the board's **layout**, the prefab is rebuilt. Your boards in the scene update with it.

**`.unitypackage` / folder users:** import the new version over the old one.

**Keep your own tweaks in the scene, not the prefab.** For example, a different colour on one board. Changes on a board in your scene are prefab *overrides*, and they survive updates. Changes made inside the prefab file itself are replaced when the layout changes.

**Reinstall Board Scripts** (in the EDX Assets menu, VCC installs only) copies the package's scripts in again by hand.

---

## Remove the board

1. Delete the boards from your scenes.
2. **VCC:** remove **EDX Live Weather Board** in **Manage Project**.
3. Delete the folder `Assets/EDX Assets/Weather Board/`. Delete `Assets/EDX Assets/` too if nothing else of E_DX's is in it.

---

## Next

- [Board Settings](Board-Settings): change the data URLs, refresh time, units and colours
- [EDX Assets Menu](EDX-Assets-Menu): every menu item
- [For VRChat Players](For-VRChat-Players): what your visitors will see
- [Troubleshooting](Troubleshooting)
