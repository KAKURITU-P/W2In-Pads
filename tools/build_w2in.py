#!/usr/bin/env python3
"""Build a deterministic W2IN 0.1 package, optionally signed.

This is an independent implementation of the public package format pinned to
W2IN v0.1.0-beta.8 (docs/05-package-format.md; the format documents, schema
and SDK are unchanged in beta.9). It does not import Runtime Core.

Usage:
    python tools/build_w2in.py packages/vn dist/dev/VN.w2in
    python tools/build_w2in.py packages/vn dist/VN.w2in --key <private> --key-id <id>

Without --key the output is unsigned. With --key and --key-id the manifest is
signed with Ed25519 and META-INF/publisher.json + publisher.sig are added. A
failed signing operation stops the build; it never falls back to unsigned.
The private key is never printed.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path

MAX_ENTRIES = 512
MAX_ENTRY_BYTES = 8 * 1024 * 1024
MAX_TOTAL_BYTES = 32 * 1024 * 1024
MAX_MANIFEST_BYTES = 64 * 1024
MAX_PATH_LENGTH = 180
MAX_PERMISSIONS = 16
MAX_ICON_BYTES = 512 * 1024
MAX_ICON_DIMENSION = 1024
ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)

KNOWN_PERMISSIONS = {
    "input.keyboard", "input.pointer", "input.scroll", "input.text",
    "storage.private", "display.info", "storage.document", "feedback.haptic",
    "clipboard.write", "system.share", "input.display-touch", "session.disconnect",
}

ID_RE = re.compile(r"^[a-z][a-z0-9]*([._-][a-z0-9]+)*$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+([+-][0-9A-Za-z.-]+)?$")
SPEC_RE = re.compile(r"^0\.1(\.\d+)?$")


class PackageError(Exception):
    pass


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_path(path: str) -> bool:
    if not path or len(path) > MAX_PATH_LENGTH:
        return False
    if path.startswith("/") or "\\" in path or ":" in path or "\x00" in path:
        return False
    parts = path.split("/")
    return all(part not in ("", ".", "..") for part in parts)


def stable_json(value: object) -> str:
    """Match the reference StableJson: sorted keys, 2 spaces, trailing newline."""
    out: list[str] = []

    def indent(level: int) -> None:
        out.append("  " * level)

    def write(item: object, level: int) -> None:
        if item is None:
            out.append("null")
        elif item is True:
            out.append("true")
        elif item is False:
            out.append("false")
        elif isinstance(item, str):
            out.append(json.dumps(item, ensure_ascii=False))
        elif isinstance(item, int):
            out.append(str(item))
        elif isinstance(item, float):
            out.append(str(int(item)) if item == int(item) else repr(item))
        elif isinstance(item, dict):
            out.append("{\n")
            keys = sorted(item.keys())
            for index, key in enumerate(keys):
                indent(level + 1)
                out.append(json.dumps(key, ensure_ascii=False))
                out.append(": ")
                write(item[key], level + 1)
                if index != len(keys) - 1:
                    out.append(",")
                out.append("\n")
            indent(level)
            out.append("}")
        elif isinstance(item, list):
            if not item:
                out.append("[]")
                return
            out.append("[\n")
            for index, entry in enumerate(item):
                indent(level + 1)
                write(entry, level + 1)
                if index != len(item) - 1:
                    out.append(",")
                out.append("\n")
            indent(level)
            out.append("]")
        else:
            raise PackageError(f"unsupported JSON value: {type(item)!r}")

    write(value, 0)
    out.append("\n")
    return "".join(out)


def load_manifest(path: Path) -> dict:
    if not path.is_file():
        raise PackageError(f"manifest.json not found: {path}")
    raw = path.read_bytes()
    if len(raw) > MAX_MANIFEST_BYTES:
        raise PackageError("manifest.json is too large")
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PackageError(f"manifest.json is not valid UTF-8 JSON: {error}") from error
    if not isinstance(manifest, dict):
        raise PackageError("manifest.json must be an object")
    return manifest


def permission_ids(manifest: dict) -> list[str]:
    permissions = manifest.get("permissions")
    if permissions is None:
        return []
    if isinstance(permissions, list):
        entries = permissions
    elif isinstance(permissions, dict):
        unknown = set(permissions.keys()) - {"required", "optional"}
        if unknown:
            raise PackageError(f"unknown permissions fields: {sorted(unknown)}")
        entries = list(permissions.get("required") or []) + list(permissions.get("optional") or [])
    else:
        raise PackageError("permissions must be an array or an object")

    ids: list[str] = []
    for entry in entries:
        if isinstance(entry, str):
            permission = entry
        elif isinstance(entry, dict):
            permission = entry.get("id")
            reason = entry.get("reason")
            if reason is not None and (not isinstance(reason, str) or len(reason) > 280):
                raise PackageError(f"invalid permission reason for {permission!r}")
        else:
            raise PackageError(f"invalid permission entry: {entry!r}")
        if not isinstance(permission, str) or permission not in KNOWN_PERMISSIONS:
            raise PackageError(f"unknown permission: {permission!r}")
        if permission in ids:
            raise PackageError(f"duplicate permission: {permission}")
        ids.append(permission)
    if len(ids) > MAX_PERMISSIONS:
        raise PackageError("too many permissions")
    return ids


def icon_dimensions(data: bytes) -> tuple[int, int]:
    """Mirror PackageReader.validateIcon (W2IN v0.1.0-beta.8)."""
    if len(data) >= 24 and data[:4] == b"\x89PNG":
        width = int.from_bytes(data[16:20], "big")
        height = int.from_bytes(data[20:24], "big")
        return width, height
    if len(data) >= 4 and data[:2] == b"\xff\xd8":
        index = 2
        while index + 9 < len(data):
            if data[index] != 0xFF:
                index += 1
                continue
            marker = data[index + 1]
            if marker in list(range(0xC0, 0xC4)) + list(range(0xC5, 0xC8)) + \
                    list(range(0xC9, 0xCC)) + list(range(0xCD, 0xD0)):
                height = (data[index + 5] << 8) | data[index + 6]
                width = (data[index + 7] << 8) | data[index + 8]
                return width, height
            length = (data[index + 2] << 8) | data[index + 3]
            if length < 2:
                break
            index += 2 + length
        raise PackageError("invalid JPEG icon")
    raise PackageError("icon must be PNG or JPEG")


def validate_icon(manifest: dict, files: dict[str, bytes]) -> None:
    icon = manifest.get("icon")
    if icon is None:
        return
    if not isinstance(icon, str):
        raise PackageError("icon must be a string")
    extension = icon.rsplit(".", 1)[-1].lower() if "." in icon else ""
    if (not safe_path(icon)
            or icon == "manifest.json"
            or icon.startswith(("META-INF/", ".w2in/", "__w2in/"))
            or extension not in ("png", "jpg", "jpeg")):
        raise PackageError(f"invalid icon path: {icon!r}")
    data = files.get(icon)
    if data is None:
        raise PackageError(f"icon is missing: {icon}")
    if len(data) > MAX_ICON_BYTES:
        raise PackageError("icon is too large")
    width, height = icon_dimensions(data)
    if not (1 <= width <= MAX_ICON_DIMENSION and 1 <= height <= MAX_ICON_DIMENSION):
        raise PackageError("icon dimensions are out of range")


def validate_manifest(manifest: dict, files: dict[str, bytes]) -> None:
    package_id = manifest.get("id")
    if not isinstance(package_id, str) or not 3 <= len(package_id) <= 64 or not ID_RE.match(package_id):
        raise PackageError(f"invalid package id: {package_id!r}")
    name = manifest.get("name")
    if not isinstance(name, str) or not 1 <= len(name) <= 64 or any(ord(c) < 32 for c in name):
        raise PackageError("invalid package name")
    version = manifest.get("version")
    if not isinstance(version, str) or not VERSION_RE.match(version):
        raise PackageError(f"invalid package version: {version!r}")
    spec = manifest.get("specVersion")
    if not isinstance(spec, str) or not SPEC_RE.match(spec):
        raise PackageError(f"unsupported specVersion: {spec!r}")
    entry = manifest.get("entry")
    if not isinstance(entry, str) or not safe_path(entry) or not entry.endswith(".html"):
        raise PackageError(f"invalid entry: {entry!r}")
    if entry.startswith("META-INF/") or entry.startswith(".w2in/"):
        raise PackageError("entry may not be in a reserved directory")
    if entry not in files:
        raise PackageError(f"entry is not present in the package: {entry}")
    description = manifest.get("description")
    if description is not None and (not isinstance(description, str) or len(description) > 280):
        raise PackageError("description must be at most 280 characters")
    protocol = manifest.get("protocol")
    if not isinstance(protocol, dict):
        raise PackageError("protocol is required")
    minimum = protocol.get("min")
    maximum = protocol.get("max")
    if not isinstance(minimum, int) or not isinstance(maximum, int):
        raise PackageError("protocol min/max must be integers")
    if minimum < 1 or maximum < minimum or not minimum <= 1 <= maximum:
        raise PackageError("protocol must include version 1")
    permission_ids(manifest)
    validate_icon(manifest, files)


def collect_files(source: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    total = 0
    for path in sorted(source.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(source).as_posix()
        if relative == "manifest.json" or relative.startswith("META-INF/") or relative.startswith(".w2in/"):
            continue
        if not safe_path(relative):
            raise PackageError(f"unsafe path: {relative!r}")
        data = path.read_bytes()
        if len(data) > MAX_ENTRY_BYTES:
            raise PackageError(f"file is too large: {relative}")
        total += len(data)
        files[relative] = data
    if not files:
        raise PackageError("package has no files besides manifest.json")
    if len(files) > MAX_ENTRIES - 8:
        raise PackageError("too many files")
    if total > MAX_TOTAL_BYTES:
        raise PackageError("package is too large")
    return files


def build_zip(entries: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in entries.items():
            info = zipfile.ZipInfo(name, date_time=ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 0
            info.external_attr = 0
            info.internal_attr = 0
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    return buffer.getvalue()


def read_package(payload: bytes) -> tuple[dict, bytes, dict[str, bytes], dict[str, bytes]]:
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise PackageError("duplicate ZIP entries")
        for name in names:
            if not safe_path(name):
                raise PackageError(f"unsafe ZIP entry: {name!r}")
        manifest_raw = archive.read("manifest.json")
        manifest = json.loads(manifest_raw.decode("utf-8"))
        content: dict[str, bytes] = {}
        meta: dict[str, bytes] = {}
        for name in names:
            if name == "manifest.json":
                continue
            data = archive.read(name)
            if name.startswith("META-INF/"):
                meta[name] = data
            else:
                content[name] = data
    return manifest, manifest_raw, content, meta


def verify_signature(meta: dict[str, bytes], manifest_raw: bytes) -> dict:
    signature = meta.get("META-INF/publisher.sig")
    publisher_raw = meta.get("META-INF/publisher.json")
    if signature is None and publisher_raw is None:
        return {"present": False, "verified": False, "keyId": None,
                "publicKey": None, "publicKeySha256": None}
    if signature is None or publisher_raw is None:
        raise PackageError("incomplete signature metadata")
    try:
        publisher = json.loads(publisher_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PackageError(f"invalid META-INF/publisher.json: {error}") from error
    if not isinstance(publisher, dict):
        raise PackageError("invalid META-INF/publisher.json")
    if publisher.get("algorithm") != "ed25519":
        raise PackageError("unsupported signature algorithm")
    key_id = publisher.get("keyId")
    if not isinstance(key_id, str) or not 1 <= len(key_id) <= 128:
        raise PackageError("signature keyId is missing or too long")
    try:
        public_key = base64.b64decode(str(publisher.get("publicKey", "")), validate=True)
    except Exception as error:  # noqa: BLE001 - any Base64 error is invalid input
        raise PackageError(f"invalid signature publicKey: {error}") from error
    if len(public_key) != 32:
        raise PackageError("signature publicKey must be 32 bytes")
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError as error:
        raise PackageError("cryptography is required to verify signed packages") from error
    try:
        Ed25519PublicKey.from_public_bytes(public_key).verify(signature, manifest_raw)
    except InvalidSignature as error:
        raise PackageError("signature verification failed") from error
    return {
        "present": True,
        "verified": True,
        "keyId": key_id,
        "publicKey": base64.b64encode(public_key).decode("ascii"),
        "publicKeySha256": sha256_hex(public_key),
    }


def verify_package_full(payload: bytes) -> dict:
    manifest, manifest_raw, files, meta = read_package(payload)
    integrity = manifest.get("integrity") or {}
    hashes = integrity.get("files") or {}
    if integrity.get("algorithm") != "sha256":
        raise PackageError("integrity algorithm must be sha256")
    if set(hashes) != set(files):
        raise PackageError("integrity does not list exactly the packaged files")
    for path, data in files.items():
        if hashes[path] != sha256_hex(data):
            raise PackageError(f"integrity mismatch: {path}")
    validate_manifest(manifest, files)
    signature = verify_signature(meta, manifest_raw)
    return {
        "manifest": manifest,
        "manifestRaw": manifest_raw,
        "files": files,
        "meta": meta,
        "signature": signature,
    }


def verify_package(payload: bytes) -> tuple[dict, dict[str, bytes]]:
    result = verify_package_full(payload)
    return result["manifest"], result["files"]


def load_private_key(path: Path):
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise PackageError(f"cannot read private key: {error.strerror or error}") from error
    try:
        seed = base64.b64decode("".join(text.split()), validate=True)
    except Exception as error:  # noqa: BLE001 - any Base64 error is invalid input
        raise PackageError(f"private key is not valid Base64: {error}") from error
    if len(seed) != 32:
        raise PackageError("private key must be a 32-byte Ed25519 seed")
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    except ImportError as error:
        raise PackageError("cryptography is required for signed builds") from error
    private_key = Ed25519PrivateKey.from_private_bytes(seed)
    public_key = private_key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return private_key, public_key


def build(source: Path, output: Path, key_file: Path | None = None,
          key_id: str | None = None) -> dict:
    if (key_file is None) != (key_id is None):
        raise PackageError("--key and --key-id must be given together")
    manifest = load_manifest(source / "manifest.json")
    files = collect_files(source)
    hashes = {path: sha256_hex(data) for path, data in files.items()}
    manifest["integrity"] = {"algorithm": "sha256", "files": hashes}
    manifest_bytes = stable_json(manifest).encode("utf-8")
    if len(manifest_bytes) > MAX_MANIFEST_BYTES:
        raise PackageError("manifest.json is too large")
    validate_manifest(manifest, files)

    entries: dict[str, bytes] = {"manifest.json": manifest_bytes}
    for path, data in files.items():
        entries[path] = data

    signed = key_file is not None
    if signed:
        private_key, public_key = load_private_key(key_file)
        signature = private_key.sign(manifest_bytes)
        publisher = stable_json({
            "algorithm": "ed25519",
            "keyId": key_id,
            "publicKey": base64.b64encode(public_key).decode("ascii"),
        }).encode("utf-8")
        entries["META-INF/publisher.sig"] = signature
        entries["META-INF/publisher.json"] = publisher

    payload = build_zip(entries)
    verified = verify_package_full(payload)
    if signed and not verified["signature"]["verified"]:
        raise PackageError("self-check: signature does not verify")
    if not signed and verified["signature"]["present"]:
        raise PackageError("self-check: unexpected signature")

    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(output.name + ".tmp")
    temporary.write_bytes(payload)
    temporary.replace(output)

    loaded = verified["manifest"]
    return {
        "output": str(output),
        "bytes": len(payload),
        "id": loaded["id"],
        "version": loaded["version"],
        "manifestSha256": sha256_hex(manifest_bytes),
        "files": sorted(files),
        "signed": signed,
        "keyId": key_id if signed else None,
        "publicKeySha256": verified["signature"]["publicKeySha256"],
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Build a deterministic W2IN 0.1 package (optionally signed)")
    parser.add_argument("source", type=Path, help="package directory containing manifest.json")
    parser.add_argument("output", type=Path, help="output .w2in path")
    parser.add_argument("--key", type=Path, help="Ed25519 private key (Base64 32-byte seed)")
    parser.add_argument("--key-id", help="signature key ID stored in META-INF/publisher.json")
    args = parser.parse_args(argv)
    if not args.source.is_dir():
        print(f"error: source directory not found: {args.source}", file=sys.stderr)
        return 2
    try:
        result = build(args.source, args.output, args.key, args.key_id)
    except PackageError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"built:      {result['output']}")
    print(f"bytes:      {result['bytes']}")
    print(f"package:    {result['id']} {result['version']}")
    print(f"manifest:   {result['manifestSha256']}")
    print(f"signed:     {str(result['signed']).lower()}"
          + (f" ({result['keyId']})" if result["signed"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
