#!/usr/bin/env python3
"""Verify license documents, in-app license data and the v1.0.1 artifacts."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_w2in  # noqa: E402
import jsonschema  # noqa: E402

PINNED = ROOT / "signing" / "dev.w2in.pads.json"
# Fingerprint of the key that signed the published v0.2.3 pre-release.
V023_PUBLIC_KEY_SHA256 = "e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d"
PACKAGES = (("vn", "VN.w2in", "dev.w2in.vn"), ("fx", "FX.w2in", "dev.w2in.fx"))
LICENSE_FILES = ("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md")


def embedded_license_data(text: str) -> dict:
    start = text.index("{")
    end = text.rindex("}")
    return json.loads(text[start:end + 1])


class LicenseSourceTest(unittest.TestCase):
    def test_generated_sources_are_current(self) -> None:
        process = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "generate_license_data.py"), "--check"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)

    def test_package_license_copy_is_the_apache_text(self) -> None:
        root_license = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("Apache License", root_license)
        self.assertIn("Version 2.0, January 2004", root_license)
        for name, _, _ in PACKAGES:
            packaged = (ROOT / "packages" / name / "LICENSE").read_text(encoding="utf-8")
            self.assertEqual(packaged, root_license, name)

    def test_license_data_matches_the_documents(self) -> None:
        for name, _, package_id in PACKAGES:
            directory = ROOT / "packages" / name
            manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
            data = embedded_license_data(
                (directory / "content" / "license-data.js").read_text(encoding="utf-8"))
            self.assertEqual(data["package"]["id"], package_id)
            self.assertEqual(data["package"]["name"], manifest["name"])
            self.assertEqual(data["package"]["version"], manifest["version"])
            self.assertEqual(data["package"]["developer"], manifest["developer"]["name"])
            self.assertEqual(data["documents"]["notice"],
                             (directory / "NOTICE").read_text(encoding="utf-8"))
            self.assertEqual(data["documents"]["thirdParty"],
                             (directory / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8"))
            self.assertEqual(data["documents"]["license"],
                             (ROOT / "LICENSE").read_text(encoding="utf-8"))


class ReleasePackageLicenseTest(unittest.TestCase):
    def load(self, name: str):
        package = ROOT / "dist" / name
        self.assertTrue(package.is_file(), f"missing {package}; run tools/build_release.py")
        return build_w2in.verify_package_full(package.read_bytes())

    def test_packages_are_version_1_0_1(self) -> None:
        for source, name, package_id in PACKAGES:
            full = self.load(name)
            manifest = json.loads(
                (ROOT / "packages" / source / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(full["manifest"]["id"], package_id, name)
            self.assertEqual(full["manifest"]["version"], "1.0.1", name)
            self.assertEqual(full["manifest"]["version"], manifest["version"], name)
            self.assertEqual(full["manifest"]["specVersion"], "0.1", name)
            self.assertEqual(full["manifest"]["protocol"], {"min": 1, "max": 1}, name)

    def test_manifests_match_the_official_schema(self) -> None:
        schema = json.loads(
            (ROOT / "spec" / "w2in-0.1" / "manifest.schema.json").read_text(encoding="utf-8"))
        for source, name, _ in PACKAGES:
            manifest = json.loads(
                (ROOT / "packages" / source / "manifest.json").read_text(encoding="utf-8"))
            # The source manifest is a template: integrity.files is generated
            # by the builder, so validate the rest against the official schema.
            source_manifest = dict(manifest)
            source_manifest.pop("integrity", None)
            jsonschema.validate(source_manifest, schema)
            jsonschema.validate(self.load(name)["manifest"], schema)

    def test_packages_contain_the_license_documents(self) -> None:
        for source, name, _ in PACKAGES:
            full = self.load(name)
            for path in LICENSE_FILES:
                self.assertIn(path, full["files"], f"{name}: {path}")
                self.assertIn(path, full["manifest"]["integrity"]["files"], f"{name}: {path}")
            self.assertEqual(full["files"]["LICENSE"],
                             (ROOT / "LICENSE").read_bytes(), name)
            self.assertEqual(full["files"]["NOTICE"],
                             (ROOT / "packages" / source / "NOTICE").read_bytes(), name)
            self.assertEqual(full["files"]["THIRD_PARTY_NOTICES.md"],
                             (ROOT / "packages" / source / "THIRD_PARTY_NOTICES.md").read_bytes(),
                             name)

    def test_embedded_license_data_is_the_packaged_copy(self) -> None:
        for source, name, _ in PACKAGES:
            full = self.load(name)
            packaged = embedded_license_data(
                full["files"]["content/license-data.js"].decode("utf-8"))
            source_data = embedded_license_data(
                (ROOT / "packages" / source / "content" / "license-data.js").read_text(encoding="utf-8"))
            self.assertEqual(packaged, source_data, name)
            self.assertEqual(packaged["documents"]["license"],
                             full["files"]["LICENSE"].decode("utf-8"), name)

    def test_signature_is_the_pinned_key_and_continues_v0_2_3(self) -> None:
        pinned = json.loads(PINNED.read_text(encoding="utf-8"))
        self.assertEqual(pinned["publicKeySha256"], V023_PUBLIC_KEY_SHA256)
        for _, name, _ in PACKAGES:
            signature = self.load(name)["signature"]
            self.assertTrue(signature["present"], name)
            self.assertTrue(signature["verified"], name)
            self.assertEqual(signature["keyId"], "dev.w2in.pads", name)
            self.assertEqual(signature["publicKeySha256"], V023_PUBLIC_KEY_SHA256, name)

    def test_unsigned_builds_are_deterministic(self) -> None:
        for source, _, _ in PACKAGES:
            with tempfile.TemporaryDirectory() as tmp:
                first = Path(tmp) / "first.w2in"
                second = Path(tmp) / "second.w2in"
                build_w2in.build(ROOT / "packages" / source, first)
                build_w2in.build(ROOT / "packages" / source, second)
                self.assertEqual(first.read_bytes(), second.read_bytes(), source)


if __name__ == "__main__":
    unittest.main()
