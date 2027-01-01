// Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// Copies the board page from ../desktop-app into dist/ so the Windows and Mac apps and the
// Edge app always show exactly the same page. There is only one copy to edit.
import { copyFileSync, mkdirSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const dist = join(here, "dist");
const page = join(here, "..", "desktop-app", "index.html");
try {
  rmSync(dist, { recursive: true, force: true });
  mkdirSync(dist);
  copyFileSync(page, join(dist, "index.html"));
  console.log("Copied desktop-app/index.html into windows-app/dist/");
} catch (e) {
  console.error(`
  E_DX stole your cookie, and E_DX broke something. Run!

  The build couldn't copy the board page:
      ${e.code === "ENOENT" ? "missing file: " + page : e.message}

  The app is built from vrchat/desktop-app/index.html, so build from a
  full copy of the repo (git clone, or GitHub's "Download ZIP"), not this folder alone.
`);
  process.exit(1);
}
