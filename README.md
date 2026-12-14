# W2In-Pads

W2IN 向けの VN / FX Input パッケージを、W2IN 本体から独立して開発するリポジトリ。

WingRDPad-VN / WingRDPad-FX の外観・操作体系・入力挙動を忠実に再現することを
目的とする。W2IN の Runtime Core、Box、トランスポート、セキュリティ基盤は
このリポジトリに含まない。W2IN は外部の公開規格・実行環境として参照する。

## パッケージ

| パッケージ | ID | バージョン | 状態 |
| --- | --- | --- | --- |
| VN | `dev.w2in.vn` | 0.2.2（未リリース） | 未署名の検証用ビルド |
| FX | `dev.w2in.fx` | 0.2.2（未リリース） | 未署名の検証用ビルド |

パッケージ ID は既存の公式 W2IN 版から変更していない。秘密鍵は含まず、
署名済みリリースは鍵の保持者が作成する（[`SIGNING.md`](SIGNING.md)）。

本家 Android アプリのアイコンを `assets/icon.png` として同梱し、manifest の
`icon` に指定している。アイコン表示には W2IN Box **beta.8 以降**が必要で、
beta.7 でもパッケージ自体は実行できる（[`docs/icon-migration.md`](docs/icon-migration.md)）。

## W2IN 参照バージョン（固定）

- リポジトリ: <https://github.com/KAKURITU-P/W2In>
- タグ / コミット: `v0.1.0-beta.8` / `9b921d2`
- 仕様: W2IN 0.1（`protocolVersion` 1）
- SDK: Runtime が `/__w2in/sdk.js` として配信するものを使用（同梱しない）
- Schema / 型定義: [`spec/w2in-0.1/`](spec/w2in-0.1/) に参照時点の
  `manifest.schema.json` と `w2in-sdk.d.ts` を保存

参照バージョンの詳細とライセンスは
[`docs/provenance.md`](docs/provenance.md) を参照。

## ビルド

必要: Python 3.11+（標準ライブラリのみ）。Android SDK や Node.js は不要。

```powershell
python tools/build_w2in.py packages/vn dist/VN.w2in
python tools/build_w2in.py packages/fx dist/FX.w2in
python tools/inspect_w2in.py dist/VN.w2in
```

ビルドは決定的である（同じ入力から同じバイト列）。ZIP エントリは固定順・
1980-01-01 のタイムスタンプ、manifest はキーを辞書順に並べた安定 JSON、
`integrity.files` は全 content ファイルの SHA-256 を持つ。

`tools/build_w2in.py` は W2IN 0.1 の公開パッケージ形式を独自実装したもので、
Runtime Core を import しない。出力が W2IN `v0.1.0-beta.8` の公式
`PackageReader` で読めることは移管時に確認済み。

## テスト

```powershell
# モデルテスト（js2py が必要）
python tools/run_js_tests.py tests/vn_model.test.js tests/fx_model.test.js

# パッケージビルダーのテスト（標準ライブラリのみ）
python -m unittest discover -s tests -p "test_*.py"

# i18n キーの抜け検査
python tools/check_i18n.py

# ブラウザ操作テスト
python verification/preview_server.py --port 8766
# http://localhost:8766/tests/interaction.test.html
```

ブラウザ操作テストはモック SDK 上で VN/FX の入力イベント列を検証する
（直近 19 件成功、[`tests/results.json`](tests/results.json)）。

## ディレクトリ

```
packages/vn, packages/fx   パッケージ本体（manifest + content）
tools/                     ビルダー、インスペクタ、テストランナー
tests/                     モデルテスト、ブラウザ操作テスト、ビルダーテスト
verification/              プレビュー用モック SDK、画面キャプチャ、比較画像
docs/                      移植・検証記録、来歴、ポインタ倍率、仕様確認事項
spec/w2in-0.1/             W2IN 参照スキーマと SDK 型定義（固定コミット）
signing/                   署名方針と公開鍵の参照（秘密鍵なし）
dist/                      ビルド済み .w2in（未署名）
```

## データ互換性

- VN: 本家形式 `{app:"WingRDPad-VN", version:2, activePreset, presets}` と
  旧フラット形式。旧 W2IN 版の `vn.settings` を初回に新キーへ移行。
- FX: backup / selected / shared JSON、旧 `layouts` 形式、旧システムラベル。
  旧 W2IN 版の `fx.state` をそのまま読む。
- 既存利用者のプリセットは上書きしない。

## ポインタ移動量

W2IN `v0.1.0-beta.7` / `beta.8` の LegacyTcpTransport は `pointer.move` の dx/dy を
変更せず `mouse` へ渡し、WingRDP Display が `SENSITIVITY = 2` を掛ける。
本家パッドも独自に sensitivity を掛けた値を送るため、パッケージ側の倍率は
**1.0** が正しい。`docs/04-protocol.md` の `dx*2` 記述とは矛盾しており、
基盤開発担当への確認事項として記録している。経緯と確認事項は
[`docs/pointer-scaling.md`](docs/pointer-scaling.md)。

## 忠実性と未確認事項

本家ソースと UI XML から要件を抽出し、メイン画面は本家キャプチャと比較した
（VN 暗色: 近接率 95.5%、FX: 98.7%）。LG WING 実機や本家 APK の実行環境は
無いため、全画面・実機 SAF・触覚・RDP 最終注入は未確認である。完全互換は
主張しない。詳細は
[`docs/vn-fx-faithful-port.md`](docs/vn-fx-faithful-port.md)。

## ライセンス

Apache License 2.0。移植元の著作権表示と来歴は
[`NOTICE`](NOTICE) と [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) に
記載している。
