# Signing policy

## Identity

| Item | Value |
| --- | --- |
| VN package ID | `dev.w2in.vn` |
| FX package ID | `dev.w2in.fx` |
| Publisher | `dev.w2in` / `W2IN Reference` |
| Existing signature key ID | `dev.w2in.reference` |
| Public key (Base64, 32 bytes) | `y3kzvQFg6AnbHC1/xiGaGYTHFeltyRj7QYnFYajRFnY=` |

The package IDs and publisher identity are kept from the existing official W2IN
packages. The public key above is stored in
[`dev.w2in.reference.public`](dev.w2in.reference.public) for continuity
reference only. It is a public value and is not a trust anchor by itself.

## Private keys

The private key is **not** in this repository and must never be committed.
`.gitignore` excludes `*.private` and `local.properties`. Releases must be
signed by the key holder outside this repository, using the W2IN release
process.

## Current artifacts

`dist/VN.w2in` and `dist/FX.w2in` are **unsigned verification builds**. They are
deterministic and valid W2IN 0.1 packages, but the W2IN runtime requires
explicit user approval for unsigned packages. They are not official releases.

## Release procedure (when the key is available)

1. Update the package versions in `packages/*/manifest.json`.
2. Build with `python tools/build_w2in.py ...`.
3. Sign the exact `manifest.json` bytes with Ed25519 and add
   `META-INF/publisher.json` and `META-INF/publisher.sig` as specified by W2IN
   0.1.
4. Verify with the official W2IN runtime and record the manifest hash and
   package fingerprint.
5. Tag the release in this repository and publish the artifacts.

Key continuity matters: if the signing key changes, the runtime's TOFU
approval must be repeated. Do not sign with a different key and present it as
an update to the official package.

## Separate key

The Android APK signing certificate of W2IN Box is a different key from the
`.w2in` publisher key. This repository does not build or sign W2IN Box.
