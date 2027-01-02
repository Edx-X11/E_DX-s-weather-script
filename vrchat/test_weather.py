# Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
"""Tests the weather file's maker and the terminal app with the things that go wrong: a connection that drops
halfway, answers that make no sense, a place that can't be fetched, and keys that aren't commands.

    python3 vrchat/test_weather.py
"""
import contextlib
import http.client
import http.server
import importlib.machinery
import importlib.util
import io
import json
import os
import pty
import random
import select
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "terminal", "edx-weather")
sys.dont_write_bytecode = True


def load(name, path):
    loader = importlib.machinery.SourceFileLoader(name, path)
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    loader.exec_module(module)
    return module


app = load("edx_weather", APP)
maker = load("generate_weather_json", os.path.join(HERE, "generate_weather_json.py"))

CITY = {"name": "Glasgow", "country": "GB", "temp_c": 9.9, "feels_c": 6.8, "humidity": 87, "wind_kph": 21.6, "desc": "Light rain",
        "icon": "rain", "is_day": True, "local_time": "2026-12-10T10:00", "utc_offset_min": 0, "high_c": 10.8, "low_c": 6.1,
        "forecast": [{"day": "Fri", "desc": "Overcast", "icon": "cloud", "high_c": 9.4, "low_c": 4.2}] * 3}
FILE = {"version": 1, "updated": "10 Dec 10:09 UTC", "updated_unix": 1796897340, "source": "Weather data by Open-Meteo.com",
        "cities": [dict(CITY, name=n) for n in ("Glasgow", "London", "New York", "Tokyo", "Sydney", "Los Angeles")]}
ODD = [None, True, -1, 1e308, float("nan"), "x\x1b[2J", "", [], {}, [[]], {"a": 1}, 2 ** 70]


def spoil(value, r):
    """The same answer with one thing in it swapped for nonsense."""
    value = json.loads(json.dumps(value))
    at = value
    while True:
        k = r.choice(list(at)) if isinstance(at, dict) else r.randrange(len(at))
        if isinstance(at[k], (dict, list)) and at[k] and r.random() < 0.7:
            at = at[k]
        else:
            at[k] = r.choice(ODD)
            return value


class Terminal(unittest.TestCase):
    def shown(self, answer):
        w = app.Weather()
        with mock.patch.object(app, "get_json", answer):
            w.refresh()
        return app.render(w, app.resolve(w, "me"), False, app.pick_status(w, True), app.Paint(False), 80, False)

    def test_connection_drops_halfway(self):
        def answer(url):
            raise http.client.IncompleteRead(b"{")
        self.assertIn("No connection", self.shown(answer))

    def test_nonsense_never_crashes_it_or_reaches_the_terminal(self):
        meteo = {"utc_offset_seconds": 0, "current": {"temperature_2m": 5, "weather_code": 3, "is_day": 1},
                 "daily": {"time": ["2026-12-10", "2026-12-11"], "weather_code": [3, 61], "temperature_2m_max": [1, 2], "temperature_2m_min": [0, 1]}}
        for seed in range(3000):
            r = random.Random(seed)
            bad = {app.PAGES: spoil(FILE, r), app.WORKER: spoil(dict(FILE, cities=[CITY]), r)}
            if seed % 3 == 0:
                bad[app.PAGES] = "not that"
            fallback = [spoil(meteo, r) for _ in range(6)]
            with self.subTest(seed=seed):
                self.assertNotIn("\x1b", self.shown(lambda url: bad.get(url, fallback)))

    def test_keys(self):
        """Arrow keys do nothing (they used to quit); u changes the units; Esc on its own quits."""
        class Site(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                body = json.dumps(FILE).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass
        site = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
        threading.Thread(target=site.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory() as home:
            # the real app, pointed at the page above
            with open(APP, encoding="utf-8") as f:
                code = f.read().replace('if not url.startswith("https://"):', "if False:")
            address = f"http://127.0.0.1:{site.server_port}/"
            copy = os.path.join(home, "app.py")
            with open(copy, "w", encoding="utf-8") as f:
                f.write(code.replace(app.WORKER, address).replace(app.PAGES, address))
            us, it = pty.openpty()
            p = subprocess.Popen([sys.executable, copy], stdin=it, stdout=it, stderr=it, close_fds=True,
                                 env=dict(os.environ, XDG_CONFIG_HOME=home, TERM="xterm", LANG="C.UTF-8", no_proxy="127.0.0.1"))
            os.close(it)

            def until(text, seconds=10):
                seen, end = "", time.time() + seconds
                while text not in seen and time.time() < end:
                    if select.select([us], [], [], 0.2)[0]:
                        with contextlib.suppress(OSError):
                            seen += os.read(us, 65536).decode("utf-8", "ignore")
                return seen
            try:
                self.assertIn("Light rain", until("Nothing is sto"))
                until("nothing more", 1)
                for key in (b"\x1b[A", b"\x1b[B", b"\x1bOP", b"\x1b[15~"):
                    os.write(us, key)
                    time.sleep(0.3)
                self.assertIsNone(p.poll(), "an arrow key closed it")
                os.write(us, b"u")
                self.assertIn("mph", until("mph"))
                os.write(us, b"\x1b")
                self.assertEqual(p.wait(10), 0)
            finally:
                p.kill()
                site.shutdown()


class Maker(unittest.TestCase):
    def make(self, fetch, online=None):
        with tempfile.TemporaryDirectory() as d:
            cities, out = os.path.join(d, "cities.txt"), os.path.join(d, "weather.json")
            with open(cities, "w", encoding="utf-8") as f:
                f.write("Glasgow,GB\nLondon,GB\nTokyo,JP\n")
            with mock.patch.object(maker, "build_city", fetch), mock.patch.object(maker, "get_json", lambda *a: online), \
                    mock.patch.object(sys, "argv", ["x", cities, out]), contextlib.redirect_stdout(io.StringIO()), \
                    mock.patch.dict(os.environ, {"PREVIOUS_WEATHER_JSON": "https://example.invalid/" if online else ""}):
                maker.main()
            with open(out, encoding="utf-8") as f:
                return json.load(f)["cities"]

    def online(self, age_hours):
        return {"updated_unix": int(time.time()), "cities": [dict(CITY, name=n, place=p, fetched_unix=int(time.time() - age_hours * 3600))
                for n, p in (("Glasgow", "Glasgow,GB"), ("London", "London,GB"), ("Tokyo", "Tokyo,JP"))]}

    @staticmethod
    def no_london(place, key):
        if place == "London,GB":
            raise RuntimeError("timed out")
        return dict(CITY, name=place.split(",")[0], temp_c=1.0)

    def test_a_missing_place_keeps_its_button(self):
        got = self.make(self.no_london, self.online(1))
        self.assertEqual([c["name"] for c in got], ["Glasgow", "London", "Tokyo"])
        self.assertEqual([c["temp_c"] for c in got], [1.0, 9.9, 1.0])

    def test_old_weather_is_blanked(self):
        london = self.make(self.no_london, self.online(7))[1]
        self.assertEqual((london["name"], london["temp_c"], london["forecast"]), ("London", None, []))
        self.assertEqual(app.temp(app.clean_city(london)["temp_c"], False), "--")

    def test_nothing_online_yet(self):
        self.assertEqual([c["name"] for c in self.make(self.no_london)], ["Glasgow", "Tokyo"])

    def test_a_dropped_connection_is_tried_again(self):
        answers = [ConnectionResetError(), http.client.IncompleteRead(b""), io.BytesIO(b'{"a": 1}')]
        with mock.patch.object(maker.urllib.request, "urlopen", side_effect=answers), mock.patch.object(maker.time, "sleep"):
            self.assertEqual(maker.get_json("https://example.invalid/", {}), {"a": 1})


if __name__ == "__main__":
    unittest.main()
