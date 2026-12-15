# Third-party notices - W2IN VN Pad

This package is distributed as part of W2In-Pads under the Apache License,
Version 2.0. It contains material derived from the projects below. Each
project remains Copyright its own authors and is licensed under its own
terms. No upstream Android application, Gradle project or W2IN Runtime is
bundled.

## 1. WingRDPad-VN

- Repository: <https://github.com/KAKURITU-P/WingRDPad-VN>
- Reference: `V1.0.1-9-g968e1d9` /
  `968e1d93f86d9c2d5ed87f0c5b4ce89f8610caf6` (2026-12-08)
- Copyright 2026 かくりつ（確率P）(kakuritu)
- License: Apache License 2.0 (the upstream `LICENSE` is retained in that
  repository)

Directly reused or adapted material:

- Launcher icon: composed from the upstream adaptive-icon resources
  (`mipmap-xxxhdpi/ic_launcher_foreground.png`, the background colour
  `#00E5FF` from `values/colors.xml`, and `mipmap-anydpi-v26/ic_launcher.xml`).
  The legacy `mipmap-xxxhdpi/ic_launcher.png` was used for comparison only.
- Japanese and English interface strings from `values/strings.xml` and
  `values-ja/strings.xml`.
- Data model and behaviour adapted from `KeyMapping.kt`, `KeyCatalog.kt` and
  `MainActivity.kt` (preset JSON formats, key catalog order, save/load hold,
  backlog, trackpad thresholds), rewritten in HTML/CSS/JavaScript as
  `vn-model.js` and `app.js`.

Reimplemented by reference (not copied):

- Screen geometry, colours and typography from the Android layout XML and
  resource values, rebuilt in CSS.
- Touch-gesture state machine from `MousePadView.kt`, `BacklogButton.kt`,
  `HoldProgressButton.kt`, `VnActionButton.kt` and `ConnectionDot.kt`,
  rewritten with Pointer Events.

Not included: upstream Android source, resources or APK, Gradle files, and
upstream dependency libraries.

## 2. W2IN

- Repository: <https://github.com/KAKURITU-P/W2In>
- Copyright 2026 W2IN contributors
- License: Apache License 2.0
- Used material: the public W2IN 0.1 package format and input protocol, and
  the W2IN SDK that the Runtime serves at `/__w2in/sdk.js` (the SDK is not
  bundled in this package).
- Reference pins (file by file):
  - `spec/w2in-0.1/manifest.schema.json` and `spec/w2in-0.1/w2in-sdk.d.ts`
    in the source repository are copies of W2IN `spec-v1.0` /
    `e1abd50` (W2IN 1.0). They are development reference material and are
    **not** included in this package.
  - The package format was reviewed against `v0.1.0-beta.8` / `9b921d2`
    (W2IN 1.0 keeps the package format at 0.1, and these manifests validate
    against the W2IN 1.0 schema).
  - Pointer behaviour was checked against `v0.1.0-beta.7` / `f933ebd` and
    is unchanged through W2IN 1.0 (`e1abd50`).

Not included: W2IN Runtime, Runtime Core, Box, transports and the Android
application.

## 3. WingRDP Display (reference only)

- Repository: WingRDP workspace (<https://github.com/KAKURITU-P/WingRDP>)
- Reference: `v1.4.2` / `f2656aa`
- Copyright 2026 かくりつ（確率P）
- License: Apache License 2.0
- Used for: reading the public TCP input protocol and the `SENSITIVITY = 2`
  behaviour when checking pointer scaling. The upstream WingRDPad license
  screens credit WingRDP as a third-party component; the WingRDP
  application, its resources and its third-party libraries are not bundled
  in this W2IN package.

## 4. Development-only tools

`js2py` (model tests), Pillow (capture comparison), Chromium (browser
interaction tests), Python and the `cryptography` package (signed builds and
signature verification) are local development tools. They are not bundled
and are not required at runtime.
