# Releases and Versions

How versions work, how to make a GitHub release, and how to publish a new VCC package version.

---

## Version numbers

**Semantic versions:** `MAJOR.MINOR.PATCH`, like `1.1.0`:
- **PATCH** (1.1.**1**): fixes only
- **MINOR** (1.**2**.0): new features that don't break anything
- **MAJOR** (**2**.0.0): changes that need people to do something, such as a new layout or removed settings

Releases are tagged **`weatherboard-<version>`**, for example `weatherboard-1.1.0`.

**Each part has its own version number,** and they don't have to match the release:

| Part | Version lives in |
|---|---|
| The release (notes, downloads) | `## Weather Board <version>` in `CHANGELOG.md` |
| The VCC package | `vrchat/vpm/com.edx-x11.weatherboard/package.json` |
| The Windows app | `vrchat/windows-app/src-tauri/tauri.conf.json` **and** `Cargo.toml` |
| The Linux app | `VERSION` in `vrchat/terminal/edx-weather` |

---

## Making a GitHub release

1. **Write the changelog.** Add a section at the top of `CHANGELOG.md`:
   ```markdown
   ## Weather Board 1.2.0

   ### What's new
   - ...
   ```
   Commit and push it (or merge the PR).
2. **Run the release.** **Actions → Release weather apps → Run workflow**. Type the version (`1.2.0`) and click **Run workflow**.
3. **Wait about 15 minutes.** The workflow:
   1. checks the version looks like `1.2.0` and that `weatherboard-1.2.0` doesn't exist yet. It **never overwrites** a release.
   2. builds the **Windows app** on Windows and runs its **unit tests and real-machine tests**. If any fail, nothing is released.
   3. builds the **Mac app** and opens it on an Apple silicon and an Intel Mac. If the weather doesn't arrive, nothing is released.
   4. checks the Windows fingerprints and builds everything else (`build.py all`)
   5. adds the Windows and Mac app files to `SHA256SUMS`
   6. takes the release notes from your changelog section, and adds a downloads table
   7. publishes **Weather Board 1.2.0** with every file attached:

| File | What |
|---|---|
| `EDX-WeatherBoard.unitypackage` | Unity package |
| `EDX-Assets-folder.zip` | drag-in folder |
| `com.edx-x11.weatherboard-<v>.zip` | VCC package |
| `EDX-Live-Weather_<v>_x64-setup.exe` | Windows app installer (per user) |
| `EDX-Live-Weather_<v>_x64.msi` | Windows app MSI |
| `EDX-Live-Weather_<v>_x64_portable.exe` | Windows app, no install |
| `EDX-Live-Weather_<v>_mac.dmg` | Mac app |
| `EDX-Weather-Windows.zip` | Edge-window app |
| `edx-weather-linux.tar.gz` | Linux terminal app |
| `SHA256SUMS` | checksums for all of the above |

**If it fails:** open the run to see which step failed. Fix it, then run the workflow again with the **same** version. A failed run publishes nothing, so the version is still free.

---

## Publishing a new VCC version

The VCC listing is rebuilt by the data workflow, so a new package version goes live without a release:

1. In `vrchat/vpm/com.edx-x11.weatherboard/package.json`, raise `"version"` (for example `1.0.0` → `1.1.0`) **and** change the version inside `"url"` to match.
2. Push to `main`.
3. The **VRChat weather board data** workflow builds the new zip and listing and publishes them, usually within 2 minutes.
4. VCC users see the update next time VCC refreshes its packages.

**Rules VCC relies on:**
- **Never change a published version's zip.** VCC checks it against the listing's SHA-256. To fix something, make a new version.
- **`build.py` stops** if the version and URL disagree.
- **Only the newest version is listed.** Users who need an older one can use its `.unitypackage` from that version's GitHub release.

---

## Releasing a new Windows app version

1. Set the same new version in `vrchat/windows-app/src-tauri/tauri.conf.json` **and** `src-tauri/Cargo.toml`.
   - Use numbers only (`1.2.0`), because MSI rejects anything else.
   - The version must go **up** for the MSI and setup `.exe` to upgrade an existing install.
2. Make a GitHub release as above. The file names follow the app's version.

**Never change `bundle.windows.wix.upgradeCode`.** It's how Windows knows a new MSI is an upgrade of the same app.

---

## Checklist before a release

- [ ] `CHANGELOG.md` has the `## Weather Board <version>` section
- [ ] Version numbers raised where things changed (table at the top)
- [ ] The **Build weather apps** run on `main` is green, including the Windows tests
- [ ] The data workflow is green and the [status page](https://edx-x11.github.io/E_DX-s-weather-script/) shows a fresh "Updated" time
- [ ] If the Worker changed: the new `worker.js` is deployed on Cloudflare
