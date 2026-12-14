#!/usr/bin/env python3
"""Tests for the standalone W2IN package builder.

Run:
    python -m unittest discover -s tests -p "test_*.py"
"""

from __future__ import annotations

import base64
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

# A valid 1x1 PNG; the builder only validates the header and dimensions.
ONE_PIXEL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")


def valid_manifest() -> dict:
    return {
        "specVersion": "0.1",
        "id": "dev.w2in.test",
        "name": "Test Pad",
        "version": "1.2.3",
        "entry": "content/index.html",
        "icon": "assets/icon.png",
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
        (package / "assets").mkdir()
        (package / "assets" / "icon.png").write_bytes(ONE_PIXEL_PNG)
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
            self.assertEqual(sorted(files), ["assets/icon.png", "content/app.js", "content/index.html"])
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

    def test_icon_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def assert_rejected(name: str, manifest: dict, icon_path: str,
                                icon_data: bytes | None) -> None:
                package = self.make_package(root / name, manifest)
                target = package / icon_path
                target.parent.mkdir(parents=True, exist_ok=True)
                if icon_data is not None:
                    target.write_bytes(icon_data)
                with self.assertRaises(build_w2in.PackageError, msg=name):
                    build_w2in.build(package, root / (name + ".w2in"))

            missing = valid_manifest()
            missing["icon"] = "assets/missing.png"
            assert_rejected("missing", missing, "assets/missing.png", None)

            bad_extension = valid_manifest()
            bad_extension["icon"] = "assets/icon.svg"
            assert_rejected("extension", bad_extension, "assets/icon.svg", ONE_PIXEL_PNG)

            reserved = valid_manifest()
            reserved["icon"] = "META-INF/icon.png"
            assert_rejected("reserved", reserved, "assets/icon.png", ONE_PIXEL_PNG)

            oversized = b"\x89PNG\r\n\x1a\n" + b"\x00" * (build_w2in.MAX_ICON_BYTES)
            assert_rejected("oversized", valid_manifest(), "assets/icon.png", oversized)

            huge = (b"\x89PNG\r\n\x1a\n" + b"\x00" * 8 +
                    (2048).to_bytes(4, "big") + (1).to_bytes(4, "big") + b"\x00" * 8)
            assert_rejected("dimensions", valid_manifest(), "assets/icon.png", huge)

            assert_rejected("not-image", valid_manifest(), "assets/icon.png", b"not an image")
            assert_rejected("empty", valid_manifest(), "assets/icon.png", b"")

    def test_signed_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = self.make_package(root)
            key_path, public_key = self.make_key(root / "test.private")
            output = root / "signed.w2in"
            result = build_w2in.build(package, output, key_path, "test.key")
            self.assertTrue(result["signed"])
            full = build_w2in.verify_package_full(output.read_bytes())
            self.assertTrue(full["signature"]["present"])
            self.assertTrue(full["signature"]["verified"])
            self.assertEqual(full["signature"]["keyId"], "test.key")
            self.assertEqual(full["signature"]["publicKeySha256"],
                             build_w2in.sha256_hex(public_key))
            self.assertIn("META-INF/publisher.sig", full["meta"])
            self.assertIn("META-INF/publisher.json", full["meta"])

    def test_unsigned_package_has_no_signature(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = self.make_package(root)
            output = root / "unsigned.w2in"
            result = build_w2in.build(package, output)
            self.assertFalse(result["signed"])
            full = build_w2in.verify_package_full(output.read_bytes())
            self.assertFalse(full["signature"]["present"])

    def test_tampered_signed_package_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = self.make_package(root)
            key_path, _ = self.make_key(root / "test.private")
            output = root / "signed.w2in"
            build_w2in.build(package, output, key_path, "test.key")

            with zipfile.ZipFile(output) as archive:
                entries = {name: archive.read(name) for name in archive.namelist()}

            manifest_tampered = dict(entries)
            manifest_tampered["manifest.json"] = entries["manifest.json"].replace(
                b'"version": "1.2.3"', b'"version": "9.9.9"')
            with self.assertRaises(build_w2in.PackageError):
                build_w2in.verify_package_full(self.rezip(manifest_tampered))

            content_tampered = dict(entries)
            content_tampered["content/app.js"] = b"var b = 2;\n"
            with self.assertRaises(build_w2in.PackageError):
                build_w2in.verify_package_full(self.rezip(content_tampered))

    def test_different_signing_keys_are_distinguished(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = self.make_package(root)
            key1, public1 = self.make_key(root / "one.private")
            key2, public2 = self.make_key(root / "two.private")
            out1 = root / "one.w2in"
            out2 = root / "two.w2in"
            build_w2in.build(package, out1, key1, "key.one")
            build_w2in.build(package, out2, key2, "key.two")
            one = build_w2in.verify_package_full(out1.read_bytes())["signature"]
            two = build_w2in.verify_package_full(out2.read_bytes())["signature"]
            self.assertNotEqual(public1, public2)
            self.assertNotEqual(one["publicKeySha256"], two["publicKeySha256"])
            self.assertEqual(one["keyId"], "key.one")
            self.assertEqual(two["keyId"], "key.two")

    def test_signing_errors_stop_the_build(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = self.make_package(root)
            key_path, _ = self.make_key(root / "test.private")
            output = root / "never.w2in"
            with self.assertRaises(build_w2in.PackageError):
                build_w2in.build(package, output, key_path, None)
            with self.assertRaises(build_w2in.PackageError):
                build_w2in.build(package, output, None, "test.key")
            with self.assertRaises(build_w2in.PackageError):
                build_w2in.build(package, output, root / "missing.private", "test.key")
            bad_key = root / "bad.private"
            bad_key.write_text("not a base64 key!", encoding="utf-8")
            with self.assertRaises(build_w2in.PackageError):
                build_w2in.build(package, output, bad_key, "test.key")
            short_key = root / "short.private"
            short_key.write_text(base64.b64encode(b"short").decode(), encoding="utf-8")
            with self.assertRaises(build_w2in.PackageError):
                build_w2in.build(package, output, short_key, "test.key")
            self.assertFalse(output.exists(), "a failed signed build must not write output")

    def make_key(self, path: Path) -> tuple[Path, bytes]:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        private = Ed25519PrivateKey.generate()
        seed = private.private_bytes(
            serialization.Encoding.Raw,
            serialization.PrivateFormat.Raw,
            serialization.NoEncryption())
        public = private.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        path.write_text(base64.b64encode(seed).decode("ascii"), encoding="utf-8")
        return path, public

    @staticmethod
    def rezip(entries: dict[str, bytes]) -> bytes:
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, data in entries.items():
                archive.writestr(name, data)
        return buffer.getvalue()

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
