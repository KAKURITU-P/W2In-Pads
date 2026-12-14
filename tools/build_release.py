#!/usr/bin/env python3
"""Build signed release candidates for both VN and FX.

Refuses to fall back to unsigned output. The private key is read from --key and
is never printed. The derived public key fingerprint must match the pinned
value in signing/dev.w2in.pads.json.

Usage:
    python tools/build_release.py --key %USERPROFILE%/.w2in-pads/keys/dev.w2in.pads.private
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_w2in  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PINNED = ROOT / "signing" / "dev.w2in.pads.json"
PACKAGES = (("vn", "VN.w2in"), ("fx", "FX.w2in"))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build signed VN/FX release candidates")
    parser.add_argument("--key", type=Path, required=True, help="Ed25519 private key (never printed)")
    parser.add_argument("--key-id", default=None, help="must match the pinned key ID")
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    args = parser.parse_args(argv)

    try:
        pinned = json.loads(PINNED.read_text(encoding="utf-8"))
        key_id = args.key_id or pinned["keyId"]
        if key_id != pinned["keyId"]:
            raise build_w2in.PackageError(
                f"key ID {key_id!r} does not match pinned {pinned['keyId']!r}")
        _, public_key = build_w2in.load_private_key(args.key)
        fingerprint = build_w2in.sha256_hex(public_key)
        if fingerprint != pinned["publicKeySha256"]:
            raise build_w2in.PackageError(
                "the supplied key does not match the pinned official public key")

        args.out.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=args.out, prefix=".release-") as tmp:
            staging = Path(tmp)
            outputs = []
            for directory, name in PACKAGES:
                result = build_w2in.build(
                    ROOT / "packages" / directory, staging / name,
                    key_file=args.key, key_id=key_id)
                if not result["signed"]:
                    raise build_w2in.PackageError("release build is not signed")
                if result["publicKeySha256"] != pinned["publicKeySha256"]:
                    raise build_w2in.PackageError("signature public key mismatch")
                outputs.append((staging / name, name, result))
            sums = "".join(f"{sha256_file(path)}  {name}\n" for path, name, _ in outputs)
            (staging / "SHA256SUMS.txt").write_text(sums, encoding="utf-8", newline="\n")
            for path, name, _ in outputs:
                shutil.copyfile(path, args.out / name)
            shutil.copyfile(staging / "SHA256SUMS.txt", args.out / "SHA256SUMS.txt")
    except (build_w2in.PackageError, OSError, KeyError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print(f"keyId:      {key_id}")
    print(f"key sha256: {fingerprint}")
    for _, name, result in outputs:
        print(f"built:      {name} {result['bytes']} bytes signed=true")
    print("checksums:  SHA256SUMS.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
