#!/usr/bin/env python3
"""Inspect and verify a .w2in package without Runtime Core.

Usage:
    python tools/inspect_w2in.py dist/VN.w2in
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_w2in  # noqa: E402


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Inspect a .w2in package")
    parser.add_argument("package", type=Path)
    args = parser.parse_args(argv)
    if not args.package.is_file():
        print(f"error: package not found: {args.package}", file=sys.stderr)
        return 2
    payload = args.package.read_bytes()
    try:
        manifest, files = build_w2in.verify_package(payload)
    except build_w2in.PackageError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        names = archive.namelist()
        manifest_raw = archive.read("manifest.json")
        signature_present = "META-INF/publisher.sig" in names
        publisher = None
        if "META-INF/publisher.json" in names:
            publisher = json.loads(archive.read("META-INF/publisher.json").decode("utf-8"))

    protocol = manifest.get("protocol") or {}
    publisher_manifest = manifest.get("publisher") or {}
    print(f"id:          {manifest.get('id')}")
    print(f"name:        {manifest.get('name')}")
    print(f"version:     {manifest.get('version')}")
    print(f"spec:        {manifest.get('specVersion')}")
    print(f"protocol:    {protocol.get('min')}..{protocol.get('max')}")
    print(f"entry:       {manifest.get('entry')}")
    print(f"publisher:   {publisher_manifest.get('id', '-')} / {publisher_manifest.get('name', '-')}")
    print(f"manifest:    {hashlib.sha256(manifest_raw).hexdigest()}")
    print(f"signature:   present={signature_present} keyId={(publisher or {}).get('keyId', '-')}")
    print("integrity:   OK")
    print("files:")
    for path in sorted(files):
        print(f"  {len(files[path]):7d}  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
