#!/usr/bin/env python3
"""Capture the screens fixed in v1.0.1 (VN settings field, FX assignment).

The preview server must be running::

    python verification/preview_server.py --port 8767
    python verification/captures/capture_v101.py --port 8767

Requires Chrome and ``websocket-client``. Screenshots are written under
``verification/captures/{vn,fx}/``.
"""

from __future__ import annotations

import argparse
import subprocess
import tempfile
import time
from pathlib import Path

from capture_license import Tab, find_chrome, http

ROOT = Path(__file__).resolve().parent.parent.parent

VN_OPEN_SETTINGS = """
(function () {
  document.getElementById('btn-settings').click();
  var block = document.querySelector('.slot-block');
  var select = block.querySelector('select');
  select.value = '1';
  select.dispatchEvent(new Event('change', { bubbles: true }));
  block.querySelector('input.slot-text').focus();
  return true;
})()
"""

FX_OPEN_ASSIGN = """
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
  tap(17.5 * cw, ch, 1);        // settings / edit mode
  tap(10.5 * cw, ch, 2);        // edit -> preset dialog
  document.getElementById('preset-close').click();
  tap(4 * cw + 9, 2 * ch + 9, 3);  // the A key badge -> assignment dialog
  return document.getElementById('assign-dialog').open;
})()
"""

TASKS = (
    # directory, file name, language, theme, width, height, opener
    ("vn", "vn-settings-slot-ja-393x451.png", "ja", "light", 393, 451, VN_OPEN_SETTINGS),
    ("vn", "vn-settings-slot-en-320x400-dark.png", "en", "dark", 320, 400, VN_OPEN_SETTINGS),
    ("fx", "fx-assign-dialog-ja-320x400.png", "ja", "light", 320, 400, FX_OPEN_ASSIGN),
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8767, help="preview server port")
    parser.add_argument("--debug-port", type=int, default=9225)
    parser.add_argument("--chrome", default=None)
    args = parser.parse_args()

    chrome = args.chrome or find_chrome()
    profile = tempfile.mkdtemp(prefix="w2in-v101-capture-")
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
        for directory, name, lang, theme, width, height, opener in TASKS:
            url = (f"http://localhost:{args.port}/packages/{directory}/content/index.html"
                   f"?lang={lang}&theme={theme}")
            tab = Tab(args.debug_port, url)
            try:
                tab.send("Emulation.setDeviceMetricsOverride", {
                    "width": width, "height": height,
                    "deviceScaleFactor": 1, "mobile": False,
                })
                tab.navigate(url)
                time.sleep(0.5)
                if not tab.evaluate(opener):
                    raise RuntimeError(f"{name}: target screen did not open")
                time.sleep(0.3)
                output = ROOT / "verification" / "captures" / directory / name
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
