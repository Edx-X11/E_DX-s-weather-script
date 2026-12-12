# Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
"""Tests the built browser extension in a real Chromium: the popup loads the weather, picking a place and units
reaches the toolbar badge, My location works, and the options page can turn the badge off.

    python3 vrchat/browser-extension/test_extension.py <unpacked extension folder> [fixtures]

With "fixtures", the weather comes from /tmp/weather-fixture.json and /tmp/worker-fixture.json instead of the
real services. Needs: pip install playwright && playwright install chromium
"""
import asyncio, sys
from playwright.async_api import async_playwright
EXT = sys.argv[1]
FIXTURES = len(sys.argv) > 2 and sys.argv[2] == "fixtures"
problems = []


def check(ok, what):
    print(("ok  " if ok else "BAD ") + what)
    if not ok:
        problems.append(what)


async def main():
    async with async_playwright() as p:
        ctx=await p.chromium.launch_persistent_context("", channel="chromium", headless=True,
            args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}"])
        if FIXTURES:
            async def wj(route): await route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin":"*"}, body=open("/tmp/weather-fixture.json").read())
            async def wk(route): await route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin":"*"}, body=open("/tmp/worker-fixture.json").read())
            await ctx.route("https://edx-x11.github.io/**", wj)
            await ctx.route("https://edx-weather.m-simpson-unix.workers.dev/**", wk)
        sw = ctx.service_workers[0] if ctx.service_workers else await ctx.wait_for_event("serviceworker", timeout=15000)
        ext_id = sw.url.split("/")[2]
        errors=[]
        page=await ctx.new_page(); page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type=="error" else None)
        await page.set_viewport_size({"width":640,"height":448})
        await page.goto(f"chrome-extension://{ext_id}/popup.html")
        # (a polling loop, not wait_for_function: the extension's Content Security Policy rightly blocks the eval that uses)
        for _ in range(60):
            if (await page.text_content("#place")) != "Loading...":
                break
            await page.wait_for_timeout(500)
        await page.wait_for_timeout(800)
        place=await page.text_content("#place"); temp=await page.text_content("#temp")
        print("popup shows:", place, temp, "|", await page.text_content("#desc"))
        check(place not in ("Loading...", "No connection") and temp != "--", "the popup shows the weather")
        await page.screenshot(path="extension-popup.png")
        # pick Tokyo, switch to Fahrenheit, then check the badge follows
        await page.click("#city3"); await page.click("#units"); await page.wait_for_timeout(2500)
        stored=await page.evaluate("chrome.storage.local.get(['sel','fahrenheit'])")
        badge=await page.evaluate("chrome.action.getBadgeText({})"); title=await page.evaluate("chrome.action.getTitle({})")
        print("stored:", stored, "| badge:", badge, "| title:", title)
        check(stored == {"sel": 3, "fahrenheit": True}, "the place and units are shared with the badge")
        check(badge.endswith("°") and len(badge) >= 2, "the badge shows a temperature")
        check(title.startswith("EDX Live Weather: ") and ", " in title, "the button's tooltip names the place")
        await page.click("#me"); await page.wait_for_timeout(2500)
        after = await page.text_content("#place")
        print("after My location:", after, "| badge:", await page.evaluate("chrome.action.getBadgeText({})"))
        check(after not in ("", "Loading..."), "My location shows a place")
        opt=await ctx.new_page(); opt.on("pageerror", lambda e: errors.append(str(e)))
        await opt.goto(f"chrome-extension://{ext_id}/options.html"); await opt.wait_for_timeout(500)
        await opt.click("#badge"); await opt.wait_for_timeout(1500)
        off = await opt.evaluate("chrome.action.getBadgeText({})")
        check(off == "", "switching the badge off clears it")
        check(await opt.eval_on_selector("#location-section", "e=>e.hidden"), "the Firefox-only location setting stays hidden in Chromium")
        await opt.screenshot(path="extension-options.png", full_page=True)
        check(not errors, "no script errors" + (f": {errors}" if errors else ""))
        await ctx.close()
    sys.exit(1 if problems else 0)


asyncio.run(main())
