# Third-party notices

W2In-Pads is licensed under the Apache License, Version 2.0. The following
projects are the sources and references of this work. Their notices and
licenses remain with them. Nothing here makes an upstream Android
application or its dependencies part of a W2IN package.

## WingRDPad-VN

- Repository: <https://github.com/KAKURITU-P/WingRDPad-VN>
- Reference: `V1.0.1-9-g968e1d9` / `968e1d93f86d9c2d5ed87f0c5b4ce89f8610caf6` (2026-12-08)
- Copyright 2026 かくりつ（確率P）(kakuritu)
- License: Apache License 2.0
- Directly reused or adapted:
  - Launcher icon composed from the adaptive-icon foreground bitmap and the
    `#00E5FF` background colour (`values/colors.xml`); the legacy icon was
    used for comparison only.
  - Japanese/English strings from `values/strings.xml` and
    `values-ja/strings.xml`.
  - Data model and behaviour of `KeyMapping.kt`, `KeyCatalog.kt` and
    `MainActivity.kt`, rewritten in HTML/CSS/JavaScript.
- Reimplemented by reference: screen geometry and styling from the layout
  XML and resource values; gesture state machines from `MousePadView.kt`,
  `BacklogButton.kt`, `HoldProgressButton.kt`, `VnActionButton.kt` and
  `ConnectionDot.kt`, rebuilt with Pointer Events.
- Not included: the Android application, its resources/APK, Gradle files or
  dependency libraries.

## WingRDPad-FX

- Repository: <https://github.com/KAKURITU-P/WingRDPad-FX>
- Reference: `V1.0.1` / `4bc5e1a3995fdd71cb464af57825a8e0a2b3323b` (2026-12-09)
- Copyright 2026 かくりつ（確率P）(kakuritu)
- License: Apache License 2.0
- Directly reused or adapted:
  - Launcher icon composed from the adaptive-icon foreground bitmap and the
    `#00E5FF` background colour; the legacy icon was used for comparison only.
  - Japanese/English strings from `values/strings.xml` and
    `values-ja/strings.xml`.
  - Data model and behaviour of `GridPadView.kt` and `MainActivity.kt`,
    rewritten in HTML/CSS/JavaScript.
- Reimplemented by reference: Canvas drawing, colours, touch state machine
  and inertia model, rebuilt with Pointer Events.
- Not included: the Android application, its resources/APK, Gradle files or
  dependency libraries.

## W2IN

- Repository: <https://github.com/KAKURITU-P/W2In>
- Copyright 2026 W2IN contributors
- License: Apache License 2.0
- Reference versions are recorded per file; they are not a single "latest"
  pin.

| Material | Reference | Use |
| --- | --- | --- |
| `spec/w2in-0.1/manifest.schema.json` | `spec-v1.0` / `e1abd50` (W2IN 1.0) | Verbatim reference copy (source repo only) |
| `spec/w2in-0.1/w2in-sdk.d.ts` | `spec-v1.0` / `e1abd50` (W2IN 1.0) | Verbatim reference copy (source repo only) |
| Package manifest format | W2IN 0.1 public schema | `packages/*/manifest.json`, `tools/build_w2in.py` |
| Package format / icon validation | `v0.1.0-beta.8` / `9b921d2` | Independent Python implementation of the public format; W2IN 1.0 keeps the package format at 0.1 and the manifests validate against the W2IN 1.0 schema |
| Runtime SDK calls (`/__w2in/sdk.js`) | Served by the Runtime; 0.1 API | `packages/*/content/app.js` |
| Pointer-scaling check | `v0.1.0-beta.7` / `f933ebd` | Verified against the source; the pointer path is unchanged through W2IN 1.0 (`e1abd50`) |

- The W2IN Runtime, Runtime Core, Box, transports and Android application are
  not included in this repository or in the packages.

## WingRDP Display (reference only)

- Repository: WingRDP workspace (<https://github.com/KAKURITU-P/WingRDP>)
- Reference: `v1.4.2` / `f2656aa`
- Copyright 2026 かくりつ（確率P）
- License: Apache License 2.0
- Used for: reading the public TCP input protocol and the `SENSITIVITY = 2`
  behaviour when checking pointer scaling. The upstream WingRDPad license
  screens credit WingRDP as a third-party component; the WingRDP application,
  its resources and its third-party libraries (for example FreeRDP and
  OpenSSL) are not bundled in the W2IN packages.

## Development-only tools

`js2py` (model tests), Pillow (capture comparison), Chromium (browser
interaction tests), Python and `cryptography` (signed builds and signature
verification) are optional local tools. They are not bundled or required by
the packages at runtime.
