# 帰属表示の分類

W2In-Pads を構成する材料を、実際の来歴に基づいて 7 種類に分ける。参照元が
あっても、その Android アプリ全体や依存ライブラリが W2IN パッケージに
含まれるわけではない。各パッケージの同梱文書は
`packages/vn/THIRD_PARTY_NOTICES.md` と `packages/fx/THIRD_PARTY_NOTICES.md`。

## 1. W2In-Pads として新規に実装したコード

Apache License 2.0（Copyright 2026 W2IN Pads contributors）。

- `tools/build_w2in.py`, `tools/build_release.py`, `tools/inspect_w2in.py`,
  `tools/generate_license_data.py`, `tools/check_i18n.py`,
  `tools/run_js_tests.py`
- `tests/` のテスト、`verification/` のプレビューサーバー・比較・キャプチャ用
  スクリプト
- `packages/*/content/index.html`, `style.css` の W2IN 用レイアウト、および
  ライセンス画面の描画コード
- `docs/` の文書、`spec/w2in-0.1/README.md`

## 2. 原本から直接再利用・改変したコード

WingRDPad-VN / WingRDPad-FX（Apache-2.0、Copyright 2026 かくりつ（確率P））
のソースを出発点とし、HTML/CSS/JavaScript へ書き直した。

- `packages/vn/content/vn-model.js`: `KeyMapping.kt`, `KeyCatalog.kt`,
  `MainActivity.kt` のデータモデル、キーカタログ順、プリセット JSON。
- `packages/fx/content/fx-model.js`: `GridPadView.kt`, `MainActivity.kt` の
  20×24 グリッド、パレット定義、配置・重なり・スナップ、JSON。
- `packages/*/content/app.js`: 上流クラスの定数・しきい値・状態遷移
  （VN: `MainActivity`, `SettingsScreen`, `MousePadView`, `BacklogButton`,
  `HoldProgressButton`, `VnActionButton`, `ConnectionDot`。
  FX: `GridPadView`, `MainActivity`）を Pointer Events 上に移植。

## 3. 原本から直接再利用・改変した素材

- ランチャーアイコン: 上流の adaptive icon 前景ビットマップと背景色
  `#00E5FF` を合成した 256×256 PNG（`packages/*/assets/icon.png`）。
  再デザインはしていない。
- 日本語・英語の UI 文字列: 上流の `values/strings.xml` /
  `values-ja/strings.xml` を元にした文言。

## 4. 原本の外観・操作体系・入力挙動を参照して再実装したもの

- VN の画面寸法・配色・タイポグラフィ（Android layout XML と
  `values/`, `values-night/` を参照し CSS で再構築）。
- FX の Canvas 描画・配色（`GridPadView.kt` の描画式を参照して再実装）。
- タッチ／ポインタの操作体系（タップ、長押し、2 本指、フリック、
  慣性スクロールなど）。
- WingRDP Display の公開 TCP 入力プロトコルと `SENSITIVITY = 2` の挙動
  （参照のみ。WingRDP アプリとその依存ライブラリは同梱しない）。
- ライセンス画面を含むダイアログ類（Android の AlertDialog 等を DOM で代替）。

## 5. W2IN の公開規格・SDK を利用している部分

- `spec/w2in-0.1/manifest.schema.json` と `w2in-sdk.d.ts` は
  W2IN `v0.1.0-beta.9` / `2b0fed6` の参照コピー。リポジトリ内のみで、
  パッケージには含めない。
- `packages/*/manifest.json` は W2IN 0.1 の公開 manifest 形式。
- `tools/build_w2in.py` は公開パッケージ形式の独立実装（W2IN のコードを
  import しない）。アイコン検証は beta.8 の `PackageReader` を参照。
- `packages/*/content/app.js` は Runtime が配信する `/__w2in/sdk.js` を
  実行時に利用する（SDK 本体は同梱しない）。

## 6. リポジトリには存在するが配布パッケージには含まれない参照資産

- `verification/upstream/`: 本家 APK の画面キャプチャと UI XML（比較用）。
- `verification/icons/upstream/`: 上流のアイコン資産。
- `spec/w2in-0.1/`: W2IN の schema と型定義。
- `verification/captures/compare/`: 本家との比較画像と metrics。
- 上記はいずれも Apache-2.0 の帰属先を保ったままリポジトリに保持し、
  `.w2in` には入れない。

## 7. 開発時のみ使用するツール

`js2py`（モデルテスト）、Pillow（画像比較）、Chromium（ブラウザ操作テスト）、
Python、`cryptography`（署名ビルドと検証）、および W2IN 公式 `PackageReader`
の受け入れ確認用の一時 Gradle ビルド。実行時には不要で、同梱しない。

## 配布パッケージとの対応

| パッケージ内のファイル | 分類 |
| --- | --- |
| `manifest.json` | 5（W2IN 公開形式） |
| `content/index.html`, `style.css` | 1 + 4 |
| `content/*-model.js`, `app.js` | 1 + 2 + 3（文字列） |
| `content/license-data.js` | 1（生成物。本文は 3 と 5 由来） |
| `assets/icon.png` | 3 |
| `LICENSE` | W2In-Pads 本体（Apache-2.0） |
| `NOTICE`, `THIRD_PARTY_NOTICES.md` | 帰属表示 |
| `META-INF/publisher.json`, `publisher.sig` | 署名（`dev.w2in.pads`） |
