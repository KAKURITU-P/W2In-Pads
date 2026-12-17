# W2In-Pads

[日本語](README.ja.md) | [Portal](https://kakuritu-p.github.io/W2IN-Family/)

Ready-made W2IN Input packages for VN and FX use cases. Download a package and use it in a W2IN-compatible runtime without building an Input panel from scratch.

- **Good for**: Users who want practical Input panels for visual novels or a customizable pad layout.
- **What you get**: Signed VN/FX `.w2in` packages, package IDs/version info, and install/verification guidance.

## Get started

- **Download**: [Latest release](https://github.com/KAKURITU-P/W2In-Pads/releases/latest) (`.w2in` packages)
- **Requirements**: A W2IN Box / runtime environment that can install and run W2IN Input packages (icon display requires W2IN Box beta.8 or later; package itself runs on beta.7)
- **License**: Apache License 2.0 (each package includes LICENSE / NOTICE / THIRD_PARTY_NOTICES)

Before installing, verify package signatures/checksums as provided on the release page.

## Overview

W2In-Pads contains two W2IN Input packages that faithfully port the appearance and behavior of WingRDPad-VN and WingRDPad-FX. W2IN core/runtime/Box/transport/security foundations are referenced as external components and are not included in this repository.

## Packages

| Package | ID | Version | Status |
| --- | --- | --- | --- |
| VN | `dev.w2in.vn` | 1.0.1 | Signed release available |
| FX | `dev.w2in.fx` | 1.0.1 | Signed release available |

The package IDs are unchanged from existing W2IN-compatible releases. Signed builds are distributed for `dev.w2in.pads`; the private key is kept outside the repository (see [SIGNING.md](SIGNING.md)). Unsigned development builds go to `dist/dev/`.

Each package includes `LICENSE`, `NOTICE`, and `THIRD_PARTY_NOTICES.md`. Package contents, checksums, and Apache-2.0 text can also be reviewed from the in-package license screens (VN: Settings > License, FX: Settings > Edit > License).

## Native app vs W2IN package

If you are considering moving from the native WingRDPad apps to the W2IN packages, these comparisons show the native app (left) and the W2IN package (right). Both sides were captured with the same language, theme, preset and main key assignments.

The W2IN versions aim to keep the familiar look and layout of the native panels. They do not guarantee identical behavior in every detail - check the package documentation and try them in your runtime.

### VN

| Native (WingRDPad VN) | W2IN (W2In-Pads VN) |
| --- | --- |
| <img src="docs/images/vn-native.webp" alt="WingRDPad VN native app" width="240"> | <img src="docs/images/vn-w2in.webp" alt="VN W2IN package" width="240"> |

### FX

| Native (WingRDPad FX) | W2IN (W2In-Pads FX) |
| --- | --- |
| <img src="docs/images/fx-native.webp" alt="WingRDPad FX native app" width="240"> | <img src="docs/images/fx-w2in.webp" alt="FX W2IN package" width="240"> |

## Compatibility

| Item | Details |
| --- | --- |
| W2IN reference | [KAKURITU-P/W2In](https://github.com/KAKURITU-P/W2In) (`spec-v1.0` / `e1abd50`, W2IN 1.0 reference; see [docs/versioning.md](docs/versioning.md)) |
| Package format | `specVersion` 0.1 |
| Session protocol | `protocolVersion` 1 |
| Icons | `assets/icon.png` referenced by manifest `icon`; icon display requires W2IN Box beta.8+ |

## Usage

1. Download the `.w2in` package from the release page.
2. Install/import it into your W2IN Box / compatible runtime.
3. Select the VN or FX Input in the host app and use it as an Input.

For VN/FX behavior details and parity notes, see [docs/vn-fx-faithful-port.md](docs/vn-fx-faithful-port.md) and [CHANGELOG.md](CHANGELOG.md).

## Security and limitations

- **Signing**: Official distributed packages are signed. Do not commit private keys or secrets; follow [SIGNING.md](SIGNING.md).
- **Unsigned migration**: Replacing an unsigned package with a signed package requires the W2IN migration procedure (see [docs/migration-unsigned-to-signed.md](docs/migration-unsigned-to-signed.md)).
- **Icon compatibility**: Older W2IN Box versions may not display package icons; this does not prevent package execution on supported runtimes.
- **Behavior scope**: This repo ports VN/FX Input behavior/UI; host/runtime/security behavior depends on W2IN Box/runtime.

## Related projects

- [W2IN Family portal](https://kakuritu-p.github.io/W2IN-Family/)
- [W2In](https://github.com/KAKURITU-P/W2In)
- [WingRDPad-VN](https://github.com/KAKURITU-P/WingRDPad-VN)
- [WingRDPad-FX](https://github.com/KAKURITU-P/WingRDPad-FX)

## Documentation and development

- [docs/](docs/)
- [CHANGELOG.md](CHANGELOG.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- Local checks: `python tools/build_w2in.py packages/vn dist/dev/VN.w2in` and `python tools/inspect_w2in.py dist/VN.w2in` (signed builds: see [SIGNING.md](SIGNING.md))

## License and notices

Apache License 2.0. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
