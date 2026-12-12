// Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
const api = globalThis.browser ?? globalThis.chrome;
const box = document.getElementById("badge");

api.storage.local.get("badge").then(({ badge = true }) => { box.checked = badge; });
box.addEventListener("change", () => {
  api.storage.local.set({ badge: box.checked }).then(() => api.runtime.sendMessage({ type: "update" })).catch(() => {});
});

// Firefox only: My location is an optional data permission that can be given or taken back here
const want = { data_collection: ["locationInfo"] };
const section = document.getElementById("location-section");
const state = document.getElementById("location-state");
const button = document.getElementById("location");

async function show() {
  let allowed;
  try { allowed = await api.permissions.contains(want); } catch { return; }   // not Firefox, or no such permissions
  section.hidden = false;
  state.textContent = allowed
    ? "Allowed. My location sends your request to E_DX's weather server, which sees your IP address."
    : "Not allowed. The popup shows the place in your time zone instead.";
  button.textContent = allowed ? "Stop using My location" : "Allow My location";
}

button.addEventListener("click", async () => {
  try {
    if (await api.permissions.contains(want)) await api.permissions.remove(want);
    else await api.permissions.request(want);
  } catch {}
  await show();
  api.runtime.sendMessage({ type: "update" }).catch(() => {});
});

if (typeof browser !== "undefined") show();
