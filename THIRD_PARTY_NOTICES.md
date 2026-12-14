# Third-party notices

W2In-Pads is licensed under the Apache License, Version 2.0. The following
projects are the sources and references of this work. Their notices and
licenses remain with them.

## WingRDPad-VN

- Repository: <https://github.com/KAKURITU-P/WingRDPad-VN>
- Reference: `V1.0.1-9-g968e1d9` / `968e1d93f86d9c2d5ed87f0c5b4ce89f8610caf6`
- Copyright 2026 かくりつ（確率P）
- License: Apache License 2.0
- Used for: VN screen layout, interaction model, presets, JSON formats,
  key catalog and Japanese/English strings. The W2IN implementation is a
  rewrite in HTML/CSS/JavaScript; the upstream source was the reference.
  The package launcher icon is composed from this project's adaptive icon
  resources (`mipmap-xxxhdpi/ic_launcher_foreground.png`, `ic_launcher.xml`,
  `values/colors.xml`).

## WingRDPad-FX

- Repository: <https://github.com/KAKURITU-P/WingRDPad-FX>
- Reference: `V1.0.1` / `4bc5e1a3995fdd71cb464af57825a8e0a2b3323b`
- Copyright 2026 かくりつ（確率P）
- License: Apache License 2.0
- Used for: the 20x24 grid, system row, palette definitions, editing model,
  trackpad gestures, JSON formats and strings. The package launcher icon is
  composed from this project's adaptive icon resources.

## W2IN

- Repository: <https://github.com/KAKURITU-P/W2In>
- Reference: `v0.1.0-beta.7` / `f933ebd39fa0cfd1e06c7cb9bc565d59e8136a6e`
- Copyright 2026 W2IN contributors
- License: Apache License 2.0
- Used for: the public W2IN 0.1 specification and protocol. Copies of
  `manifest.schema.json` and `w2in-sdk.d.ts` are kept under `spec/w2in-0.1/`
  as reference material. The W2IN runtime and Runtime Core are not included.

## WingRDP Display

- Repository: WingRDP / LG-WING-SwivelMode-RDP-Client workspace
- Reference: `v1.4.2` / `f2656aa`
- License: Apache License 2.0
- Used for: reading the public input protocol and `SENSITIVITY = 2` behavior
  when checking pointer scaling. No Display code is included.

## Development-only tools

`js2py` (model tests), Pillow (capture comparison), Chromium (browser
interaction tests) and `cryptography` (signed builds and signature
verification) are optional local tools. They are not bundled or required by
the packages at runtime.
