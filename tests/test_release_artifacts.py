#!/usr/bin/env python3
"""Verify the signed release candidates and the unsigned development builds."""

from __future__ import annotations

import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_w2in  # noqa: E402

PINNED = ROOT / "signing" / "dev.w2in.pads.json"


class ReleaseArtifactTest(unittest.TestCase):
    def test_release_candidates_are_signed_with_the_pinned_key(self) -> None:
        pinned = json.loads(PINNED.read_text(encoding="utf-8"))
        for name in ("VN.w2in", "FX.w2in"):
            package = ROOT / "dist" / name
            full = build_w2in.verify_package_full(package.read_bytes())
            signature = full["signature"]
            self.assertTrue(signature["present"], name)
            self.assertTrue(signature["verified"], name)
            self.assertEqual(signature["keyId"], pinned["keyId"], name)
            self.assertEqual(signature["publicKeySha256"], pinned["publicKeySha256"], name)
            self.assertEqual(full["manifest"]["icon"], "assets/icon.png", name)

    def test_checksums_match_dist(self) -> None:
        sums = (ROOT / "dist" / "SHA256SUMS.txt").read_text(encoding="utf-8")
        entries = [line.split() for line in sums.splitlines() if line.strip()]
        self.assertEqual({name for _, name in entries}, {"VN.w2in", "FX.w2in"})
        for expected, name in entries:
            actual = hashlib.sha256((ROOT / "dist" / name).read_bytes()).hexdigest()
            self.assertEqual(actual, expected, name)

    def test_development_builds_are_unsigned(self) -> None:
        for name in ("VN.w2in", "FX.w2in"):
            package = ROOT / "dist" / "dev" / name
            full = build_w2in.verify_package_full(package.read_bytes())
            self.assertFalse(full["signature"]["present"], name)


if __name__ == "__main__":
    unittest.main()
