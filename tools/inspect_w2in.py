#!/usr/bin/env python3
"""Inspect and verify a .w2in package without Runtime Core.

Integrity is always checked. An embedded Ed25519 signature is verified with
the public key stored in META-INF/publisher.json (self-consistency only; it is
not a trust decision).

Usage:
    python tools/inspect_w2in.py dist/VN.w2in
"""

from __future__ import annotations

import argparse
import hashlib
import sys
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
        result = build_w2in.verify_package_full(payload)
    except build_w2in.PackageError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    manifest = result["manifest"]
    files = result["files"]
    signature = result["signature"]
    protocol = manifest.get("protocol") or {}
    publisher = manifest.get("publisher") or {}
    print(f"id:          {manifest.get('id')}")
    print(f"name:        {manifest.get('name')}")
    print(f"version:     {manifest.get('version')}")
    print(f"spec:        {manifest.get('specVersion')}")
    print(f"protocol:    {protocol.get('min')}..{protocol.get('max')}")
    print(f"entry:       {manifest.get('entry')}")
    print(f"icon:        {manifest.get('icon') or '-'}")
    print(f"publisher:   {publisher.get('id', '-')} / {publisher.get('name', '-')}")
    print(f"manifest:    {hashlib.sha256(result['manifestRaw']).hexdigest()}")
    print(f"signature:   present={signature['present']} verified={signature['verified']} "
          f"keyId={signature['keyId'] or '-'}")
    if signature["publicKeySha256"]:
        print(f"key sha256:  {signature['publicKeySha256']}")
    print("integrity:   OK")
    print("files:")
    for path in sorted(files):
        print(f"  {len(files[path]):7d}  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
