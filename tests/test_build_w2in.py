#!/usr/bin/env python3
"""Tests for the standalone W2IN package builder.

Run:
    python -m unittest discover -s tests -p "test_*.py"
"""

from __future__ import annotations

import json
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_w2in  # noqa: E402


def valid_manifest() -> dict:
    return {
        "specVersion": "0.1",
        "id": "dev.w2in.test",
        "name": "Test Pad",
        "version": "1.2.3",
        "entry": "content/index.html",
        "description": "A test package.",
        "protocol": {"min": 1, "max": 1},
        "permissions": {
            "required": [{"id": "input.keyboard", "reason": "Keys."}],
            "optional": [{"id": "storage.private", "reason": "Presets."}],
        },
    }


class BuilderTest(unittest.TestCase):
    def make_package(self, root: Path, manifest: dict | None = None) -> Path:
        package = root / "package"
        (package / "content").mkdir(parents=True)
        (package / "manifest.json").write_text(
            json.dumps(manifest or valid_manifest(), ensure_ascii=False), encoding="utf-8")
        (package / "content" / "index.html").write_text(
            "<!doctype html><title>Test</title>", encoding="utf-8")
        (package / "content" / "app.js").write_text("var a = 1;\n", encoding="utf-8")
        return package

    def test_build_is_deterministic_and_self_verifying(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = self.make_package(root)
            first = root / "first.w2in"
            second = root / "second.w2in"
            build_w2in.build(package, first)
            build_w2in.build(package, second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            manifest, files = build_w2in.verify_package(first.read_bytes())
            self.assertEqual(manifest["id"], "dev.w2in.test")
            self.assertEqual(sorted(files), ["content/app.js", "content/index.html"])
            with zipfile.ZipFile(first) as archive:
                self.assertEqual(archive.namelist()[0], "manifest.json")
                self.assertEqual(archive.infolist()[0].date_time, (1980, 1, 1, 0, 0, 0))

    def test_tampered_package_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = self.make_package(root)
            output = root / "test.w2in"
            build_w2in.build(package, output)
            with zipfile.ZipFile(output) as archive:
                entries = {name: archive.read(name) for name in archive.namelist()}
            entries["content/app.js"] = b"var b = 1;\n"
            tampered = io.BytesIO()
            with zipfile.ZipFile(tampered, "w", zipfile.ZIP_DEFLATED) as archive:
                for name, data in entries.items():
                    archive.writestr(name, data)
            with self.assertRaises(build_w2in.PackageError):
                build_w2in.verify_package(tampered.getvalue())

    def test_unsafe_paths_are_rejected(self) -> None:
        for path in ("", "/absolute", "../up", "a/../b", "a\\b", "a:b", "a\x00b"):
            self.assertFalse(build_w2in.safe_path(path), path)
        self.assertTrue(build_w2in.safe_path("content/index.html"))

    def test_manifest_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cases = []
            bad_id = valid_manifest(); bad_id["id"] = "Bad Id"; cases.append(bad_id)
            bad_entry = valid_manifest(); bad_entry["entry"] = "content/missing.html"; cases.append(bad_entry)
            bad_permission = valid_manifest()
            bad_permission["permissions"] = {"required": [{"id": "input.everything"}]}
            cases.append(bad_permission)
            duplicate = valid_manifest()
            duplicate["permissions"] = {
                "required": [{"id": "input.keyboard"}],
                "optional": [{"id": "input.keyboard"}],
            }
            cases.append(duplicate)
            long_description = valid_manifest(); long_description["description"] = "x" * 281
            cases.append(long_description)
            bad_protocol = valid_manifest(); bad_protocol["protocol"] = {"min": 2, "max": 1}
            cases.append(bad_protocol)
            for index, manifest in enumerate(cases):
                package = self.make_package(root / f"case{index}", manifest)
                with self.assertRaises(build_w2in.PackageError, msg=f"case {index}"):
                    build_w2in.build(package, root / f"case{index}.w2in")

    def test_stable_json_matches_reference_shape(self) -> None:
        value = {"b": [1, {"d": True, "c": None}], "a": "x"}
        expected = (
            "{\n"
            '  "a": "x",\n'
            '  "b": [\n'
            "    1,\n"
            "    {\n"
            '      "c": null,\n'
            '      "d": true\n'
            "    }\n"
            "  ]\n"
            "}\n"
        )
        self.assertEqual(build_w2in.stable_json(value), expected)


if __name__ == "__main__":
    unittest.main()
