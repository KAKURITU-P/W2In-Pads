# W2In-Pads v1.0.0

初の正式版（Stable Release）。VN / FX パッケージを 1.0.0 に更新した。
パッケージ ID（`dev.w2in.vn` / `dev.w2in.fx`）と署名者（`dev.w2in.pads`）は
変更していない。

## 主な変更

- **VN / FX のライセンス画面を整理・統一**。パッケージ名、パッケージ ID、
  バージョン、開発者、本体ライセンス、著作権、移植元プロジェクト、直接再利用
  したコード・素材の帰属、NOTICE、第三者帰属表示、Apache License 2.0 全文、
  原本リポジトリへの参照を、日本語 / 英語で表示する。
- **FX にライセンス画面を新設**（設定（編集モード）→ 編集 → ライセンス）。
  VN は既存の「設定 → ライセンス」を同じ構成に整理した。
- **各 `.w2in` に `LICENSE`、`NOTICE`、`THIRD_PARTY_NOTICES.md` を同梱**。
  画面表示と同梱文書は同じ原文から生成し、内容の食い違いを防いでいる。
- **帰属表示を分類・整理**（[`attribution.md`](attribution.md)）。W2IN の参照は
  資料ごとに記録し、単純に最新版へ置換していない。
  - `spec/w2in-0.1/` の schema / SDK 型定義: `v0.1.0-beta.9` / `2b0fed6`
  - パッケージ形式・アイコン検証の参照: `v0.1.0-beta.8` / `9b921d2`
  - ポインタ経路の確認: `v0.1.0-beta.7` / `f933ebd`（beta.8 / beta.9 でも同一）
- **開発者表記を KAKURITU-P に整理**（manifest の publisher / developer 名）。
  パッケージ ID、署名者 ID、署名鍵、保存データ形式は不変。

## 維持したもの

- VN: 既存の画面構成、550 ms 長押し Save / Load、Forward / Backlog、
  Trackpad、キー割り当て、プリセット、JSON 入出力。
- FX: 20×24 グリッド、操作画面と編集画面、パーツ配置・移動・削除、
  キー割り当て、Trackpad、プリセット、既存 JSON との互換性。
- パッケージ ID、署名者 `dev.w2in.pads`、既存 Ed25519 鍵、
  W2IN `specVersion` 0.1 / `protocolVersion` 1。

## 署名・更新互換性

- 既存の公式署名鍵で署名した（公開鍵 SHA-256:
  `e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d`）。
  v0.2.3 と同じ署名者・同じ鍵である。
- v0.2.3 からの更新は、同じパッケージ ID・同じ信頼主体の更新になる。
  保存データ形式は変更していない。
- **実機での上書き更新とデータ引き継ぎは未検証**。W2IN Box の更新機構と
  実機確認が必要。確認できない場合は JSON のエクスポート / インポートを使う
  （[`migration-unsigned-to-signed.md`](migration-unsigned-to-signed.md)）。

## 検証

- `python -m unittest discover -s tests -p "test_*.py"`: 24 tests OK。
- ブラウザ操作テスト: 21 件成功（VN / FX の入力回帰、ライセンス画面の日英
  表示、長文スクロール、開閉、ライセンス操作で RDP 入力を配送しないことを
  含む）。[`../tests/results.json`](../tests/results.json)
- パッケージ整合性（`integrity.files`）と Ed25519 署名を
  `tools/inspect_w2in.py` で確認。
- 同一入力からのビルドが同一バイト列になること（決定的ビルド）を確認。
- W2IN 公式 `PackageReader`（`v0.1.0-beta.9` / `2b0fed6` の `runtime-core` を
  一時コピーでビルド）でも VN / FX を読み込み、manifest、integrity、
  Ed25519 署名、署名者 ID `dev.w2in.pads`、公開鍵指紋、SHA-256 を確認した。
  W2IN リポジトリ自体は変更していない。W2IN Box 実機での取り込みは未検証。

## 既知の制約・未検証

- 実機（LG WING / WSA）でのライセンス画面の表示、SAF、クリップボード、
  触覚、RDP セッションへの最終入力注入は未検証。
- W2IN Box での上書き更新、ダウングレード警告、データ引き継ぎは未検証。
- 本家 UI との完全互換は主張しない（[`vn-fx-faithful-port.md`](vn-fx-faithful-port.md)）。
- ライセンス画面のスクリーンショットは Chrome のプレビュー環境で取得した
  （`verification/captures/vn/`, `verification/captures/fx/`）。

## 成果物

| Asset | サイズ | SHA-256 |
| --- | --- | --- |
| `VN.w2in` | 59,119 bytes | `887563e1ced2369be6d6af913d34937775a93de0ba2de5197109e3e8bb2c683f` |
| `FX.w2in` | 57,379 bytes | `c6d2b8330c7a11ad2ac10b90d23ccb4407a15f096a9aade44f56fd86adb1c835` |

`SHA256SUMS.txt` に同じ値を記載している。

---

# W2In-Pads v1.0.0 (English)

The first stable release. The VN and FX packages are version 1.0.0. Package IDs
(`dev.w2in.vn` / `dev.w2in.fx`) and the signer (`dev.w2in.pads`) are unchanged.

## Highlights

- **Reorganized and unified the VN / FX license screens.** Both show the
  package name, package ID, version, developer, license, copyright, ported
  projects, attribution for directly reused code and assets, NOTICE,
  third-party notices, the full Apache License 2.0 text and references to the
  original repositories, in Japanese and English.
- **Added a license screen to FX** (Settings/edit mode → Edit → License). The
  existing VN screen (Settings → License) now uses the same structure.
- **Each `.w2in` now contains `LICENSE`, `NOTICE` and `THIRD_PARTY_NOTICES.md`.**
  The in-app text and the packaged documents are generated from the same
  sources so they cannot disagree.
- **Reorganized attribution** ([`attribution.md`](attribution.md)). W2IN
  references are recorded per file instead of being replaced with one latest
  version:
  - schema / SDK types under `spec/w2in-0.1/`: `v0.1.0-beta.9` / `2b0fed6`
  - package format / icon validation reference: `v0.1.0-beta.8` / `9b921d2`
  - pointer path check: `v0.1.0-beta.7` / `f933ebd` (unchanged in beta.8/9)
- **Developer notation is now KAKURITU-P** in the manifest publisher/developer
  names. Package IDs, signer ID, signing key and saved-data formats are
  unchanged.

## Unchanged

- VN: screen layout, 550 ms save/load hold, Forward/Backlog, trackpad, key
  assignments, presets and JSON import/export.
- FX: 20x24 grid, operation/edit screens, place/move/delete, key assignments,
  trackpad, presets and compatibility with existing JSON.
- Package IDs, signer `dev.w2in.pads`, the existing Ed25519 key, and W2IN
  `specVersion` 0.1 / `protocolVersion` 1.

## Signature and update compatibility

- Signed with the existing official key (public-key SHA-256
  `e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d`), the
  same signer and key as v0.2.3.
- Updating from v0.2.3 keeps the same package ID and trust identity, and the
  saved-data format is unchanged.
- **In-place update and data carry-over have not been verified on a device.**
  They depend on the W2IN Box update mechanism. Export/import JSON if the data
  is not carried over ([`migration-unsigned-to-signed.md`](migration-unsigned-to-signed.md)).

## Verification

- `python -m unittest discover -s tests -p "test_*.py"`: 24 tests OK.
- Browser interaction tests: 21 passed, including the VN/FX input regression,
  Japanese/English license display, long-text scrolling, open/close, and the
  check that license interaction sends no RDP input.
- Package integrity and the Ed25519 signature were checked with
  `tools/inspect_w2in.py`.
- Deterministic builds were checked (same input produces identical bytes).
- The official W2IN `PackageReader` (`v0.1.0-beta.9` / `2b0fed6` `runtime-core`,
  built from a temporary copy of the source) also read both VN and FX
  packages and confirmed the manifest, integrity, Ed25519 signature, signer
  ID `dev.w2in.pads`, public-key fingerprint and SHA-256. The W2IN repository
  itself was not modified. Import into W2IN Box on a device is still
  unverified.

## Known limitations

- Display of the license screen on a physical device (LG WING / WSA), SAF,
  clipboard, haptics and final injection into an RDP session are unverified.
- In-place update in W2IN Box, downgrade warnings and data carry-over are
  unverified.
- Full parity with the upstream UI is not claimed
  ([`vn-fx-faithful-port.md`](vn-fx-faithful-port.md)).
- License screenshots were captured in the Chrome preview environment
  (`verification/captures/vn/`, `verification/captures/fx/`).

## Assets

| Asset | Size | SHA-256 |
| --- | --- | --- |
| `VN.w2in` | 59,119 bytes | `887563e1ced2369be6d6af913d34937775a93de0ba2de5197109e3e8bb2c683f` |
| `FX.w2in` | 57,379 bytes | `c6d2b8330c7a11ad2ac10b90d23ccb4407a15f096a9aade44f56fd86adb1c835` |

`SHA256SUMS.txt` contains the same values.
