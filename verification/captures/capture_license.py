#!/usr/bin/env python3
"""Capture the VN / FX license dialogs with headless Chrome (CDP).

The preview server must be running, for example::

    python verification/preview_server.py --port 8767
    python verification/captures/capture_license.py --port 8767

Requires Chrome and the ``websocket-client`` package. The screenshots are
written to ``verification/captures/{vn,fx}/`` at 393x451 CSS px, the small
viewport used by the interaction tests.
"""

from __future__ import annotations

import argparse
import base64
import json
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CHROME_CANDIDATES = (
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
)
VIEWPORT = {"width": 393, "height": 451, "deviceScaleFactor": 1, "mobile": False}

VN_OPEN = """
(function () {
  document.getElementById('btn-settings').click();
  var buttons = Array.prototype.slice.call(document.querySelectorAll('.button-row .small-button'));
  var target = buttons.filter(function (b) { return /ライセンス|License/.test(b.textContent); })[0];
  target.click();
  return document.getElementById('license-dialog').open;
})()
"""

FX_OPEN = """
(function () {
  var canvas = document.getElementById('pad');
  function tap(x, y, id) {
    ['pointerdown', 'pointerup'].forEach(function (type) {
      canvas.dispatchEvent(new PointerEvent(type, {
        pointerId: id, clientX: x, clientY: y, bubbles: true,
        pointerType: 'touch', buttons: type === 'pointerdown' ? 1 : 0
      }));
    });
  }
  var cw = window.innerWidth / 20, ch = window.innerHeight / 24;
  tap(17.5 * cw, ch, 91);          // settings / edit mode
  tap(10.5 * cw, ch, 92);          // edit -> preset dialog
  document.getElementById('license-open').click();
  return document.getElementById('license-dialog').open;
})()
"""

TASKS = (
    ("vn", "VN", VN_OPEN),
    ("fx", "FX", FX_OPEN),
)


def http(port: int, path: str, method: str = "GET"):
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method)
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


class Tab:
    def __init__(self, port: int, url: str) -> None:
        self.target = http(port, f"/json/new?{urllib.parse.quote(url, safe=':/?=&')}", "PUT")
        import websocket

        self.ws = websocket.create_connection(self.target["webSocketDebuggerUrl"], timeout=15)
        self.counter = 0
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Emulation.setDeviceMetricsOverride", VIEWPORT)

    def send(self, method: str, params: dict | None = None) -> dict:
        self.counter += 1
        self.ws.send(json.dumps({"id": self.counter, "method": method,
                                 "params": params or {}}))
        while True:
            message = json.loads(self.ws.recv())
            if message.get("id") == self.counter:
                if "error" in message:
                    raise RuntimeError(f"{method}: {message['error']}")
                return message.get("result") or {}

    def evaluate(self, expression: str):
        result = self.send("Runtime.evaluate", {"expression": expression,
                                                "returnByValue": True})
        return result["result"].get("value")

    def navigate(self, url: str) -> None:
        self.send("Page.navigate", {"url": url})
        deadline = time.time() + 20
        while time.time() < deadline:
            if self.evaluate("document.readyState") == "complete":
                return
            time.sleep(0.1)
        raise RuntimeError("page did not load")

    def screenshot(self, path: Path) -> None:
        data = self.send("Page.captureScreenshot", {"format": "png"})["data"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(base64.b64decode(data))

    def close(self) -> None:
        self.ws.close()


def find_chrome() -> str:
    for candidate in CHROME_CANDIDATES:
        if Path(candidate).is_file():
            return candidate
    raise SystemExit("Chrome was not found; pass --chrome")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8767, help="preview server port")
    parser.add_argument("--debug-port", type=int, default=9224)
    parser.add_argument("--chrome", default=None)
    args = parser.parse_args()

    chrome = args.chrome or find_chrome()
    profile = tempfile.mkdtemp(prefix="w2in-license-capture-")
    process = subprocess.Popen([
        chrome, "--headless=new", "--disable-gpu", "--no-first-run",
        "--remote-allow-origins=*", f"--remote-debugging-port={args.debug_port}",
        f"--user-data-dir={profile}", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                http(args.debug_port, "/json/version")
                break
            except Exception:
                time.sleep(0.2)
        base = f"http://localhost:{args.port}"
        for directory, label, opener in TASKS:
            page = f"{base}/packages/{directory}/content/index.html"
            for lang in ("ja", "en"):
                tab = Tab(args.debug_port, f"{page}?lang={lang}")
                try:
                    tab.navigate(f"{page}?lang={lang}")
                    time.sleep(0.5)
                    if not tab.evaluate(opener):
                        raise RuntimeError(f"{label} {lang}: license dialog did not open")
                    time.sleep(0.3)
                    output = ROOT / "verification" / "captures" / directory / \
                        f"{directory}-license-{lang}.png"
                    tab.screenshot(output)
                    print(f"captured: {output.relative_to(ROOT)}")
                finally:
                    tab.close()
            # A second ja capture scrolled to the full license text.
            tab = Tab(args.debug_port, f"{page}?lang=ja")
            try:
                tab.navigate(f"{page}?lang=ja")
                time.sleep(0.5)
                tab.evaluate(opener)
                tab.evaluate("""
                    (function () {
                      var body = document.getElementById('license-dialog-body');
                      body.scrollTop = body.scrollHeight;
                      return body.scrollTop;
                    })()
                """)
                time.sleep(0.2)
                output = ROOT / "verification" / "captures" / directory / \
                    f"{directory}-license-ja-scrolled.png"
                tab.screenshot(output)
                print(f"captured: {output.relative_to(ROOT)}")
            finally:
                tab.close()
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
