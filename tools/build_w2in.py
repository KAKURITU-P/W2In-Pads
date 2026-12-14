#!/usr/bin/env python3
"""Build a deterministic, unsigned W2IN 0.1 package.

This is an independent implementation of the public package format pinned to
W2IN v0.1.0-beta.7 (docs/05-package-format.md). It does not import Runtime Core.

Usage:
    python tools/build_w2in.py packages/vn dist/VN.w2in
    python tools/build_w2in.py packages/fx dist/FX.w2in

The output is unsigned. A signed release must be produced by the holder of the
official publisher key; no private key belongs in this repository.
"""

from __future__ import annotations

import argparse
import hashlib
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


def write_zip(entries: dict[str, bytes], output: Path) -> bytes:
    buffer = __import__("io").BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in entries.items():
            info = zipfile.ZipInfo(name, date_time=ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 0
            info.external_attr = 0
            info.internal_attr = 0
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    payload = buffer.getvalue()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(payload)
    return payload


def read_package(payload: bytes) -> tuple[dict, dict[str, bytes]]:
    import io

    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise PackageError("duplicate ZIP entries")
        for name in names:
            if not safe_path(name):
                raise PackageError(f"unsafe ZIP entry: {name!r}")
        manifest_raw = archive.read("manifest.json")
        manifest = json.loads(manifest_raw.decode("utf-8"))
        files = {name: archive.read(name) for name in names if name != "manifest.json"}
    return manifest, files


def verify_package(payload: bytes) -> tuple[dict, dict[str, bytes]]:
    manifest, files = read_package(payload)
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
    return manifest, files


def build(source: Path, output: Path) -> dict:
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
    payload = write_zip(entries, output)
    loaded, _ = verify_package(payload)
    return {
        "output": str(output),
        "bytes": len(payload),
        "id": loaded["id"],
        "version": loaded["version"],
        "manifestSha256": sha256_hex(manifest_bytes),
        "files": sorted(files),
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build a deterministic unsigned W2IN 0.1 package")
    parser.add_argument("source", type=Path, help="package directory containing manifest.json")
    parser.add_argument("output", type=Path, help="output .w2in path")
    args = parser.parse_args(argv)
    if not args.source.is_dir():
        print(f"error: source directory not found: {args.source}", file=sys.stderr)
        return 2
    try:
        result = build(args.source, args.output)
    except PackageError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"built:      {result['output']}")
    print(f"bytes:      {result['bytes']}")
    print(f"package:    {result['id']} {result['version']}")
    print(f"manifest:   {result['manifestSha256']}")
    print("signed:     false")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
