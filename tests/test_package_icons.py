#!/usr/bin/env python3
"""Verify the original app icons inside the built packages.

Run after rebuilding dist/:
    python -m unittest discover -s tests -p "test_*.py"
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_w2in  # noqa: E402

ICON_PATH = "assets/icon.png"
MAX_BYTES = 512 * 1024


class PackageIconTest(unittest.TestCase):
    def test_packages_contain_a_valid_icon(self) -> None:
        for name in ("VN.w2in", "FX.w2in"):
            package = ROOT / "dist" / name
            self.assertTrue(package.is_file(), f"missing {package}")
            manifest, files = build_w2in.verify_package(package.read_bytes())
            self.assertIn(ICON_PATH, files, name)
            self.assertIn(ICON_PATH, manifest["integrity"]["files"], name)
            data = files[ICON_PATH]
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n", f"{name}: PNG magic")
            self.assertLessEqual(len(data), MAX_BYTES, f"{name}: icon size")
            width = int.from_bytes(data[16:20], "big")
            height = int.from_bytes(data[20:24], "big")
            self.assertEqual((width, height), (256, 256), f"{name}: icon dimensions")
            declared = manifest.get("icon")
            if declared is not None:
                self.assertEqual(declared, ICON_PATH, f"{name}: manifest icon path")

    def test_source_assets_match_packages(self) -> None:
        for package_id, source in (("VN.w2in", "vn"), ("FX.w2in", "fx")):
            asset = ROOT / "packages" / source / ICON_PATH
            self.assertTrue(asset.is_file())
            _, files = build_w2in.verify_package((ROOT / "dist" / package_id).read_bytes())
            self.assertEqual(asset.read_bytes(), files[ICON_PATH], package_id)


if __name__ == "__main__":
    unittest.main()
