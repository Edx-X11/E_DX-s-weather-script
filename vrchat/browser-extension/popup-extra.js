// Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// What the popup adds to the shared board page (board.js, copied from desktop-app/index.html by build.py):
//  - Firefox: "My location" asks first, using Firefox's data-collection permission
//  - the place and units picked here are shared with the toolbar badge
const api = globalThis.browser ?? globalThis.chrome;
const isFirefox = typeof browser !== "undefined" && typeof browser.runtime?.getBrowserInfo === "function";

// Called by board.js before it asks the location server (build.py adds that call)
let askNow = false;
document.addEventListener("click", (e) => { if (e.target.closest && e.target.closest("#me")) askNow = true; }, true);
globalThis.edxLocationAllowed = async () => {
  if (!isFirefox) return true;
  const want = { data_collection: ["locationInfo"] };
  try {
    // Firefox only shows its prompt while a click is being handled, so ask straight away, before any await
    if (askNow) { askNow = false; return await api.permissions.request(want); }
    return await api.permissions.contains(want);
  } catch {
    return true;   // this Firefox has no data collection permissions, so there's nothing to ask
  }
};

// Keep the badge in step with the popup: the board keeps its choices in localStorage
function share() {
  let sel = "me", fahrenheit = false;
  try {
    const s = JSON.parse(localStorage.getItem("edx-weather:sel"));
    if (s === "me" || (Number.isInteger(s) && s >= 0 && s < 6)) sel = s;
    fahrenheit = JSON.parse(localStorage.getItem("edx-weather:fahrenheit")) === true;
  } catch {}
  api.storage.local.set({ sel, fahrenheit }).then(() => api.runtime.sendMessage({ type: "update" })).catch(() => {});
}
document.addEventListener("click", () => setTimeout(share, 0));
share();
