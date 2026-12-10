// Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// Copies the board page from ../desktop-app into dist/ so the Windows app and the
// Edge app always show exactly the same page. There is only one copy to edit.
import { copyFileSync, mkdirSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const dist = join(here, "dist");
rmSync(dist, { recursive: true, force: true });
mkdirSync(dist);
copyFileSync(join(here, "..", "desktop-app", "index.html"), join(dist, "index.html"));
console.log("Copied desktop-app/index.html into windows-app/dist/");
