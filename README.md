# W2In-Pads

W2IN 向けの VN / FX Input パッケージを、W2IN 本体から独立して開発するリポジトリ。

WingRDPad-VN / WingRDPad-FX の外観・操作体系・入力挙動を忠実に再現することを
目的とする。W2IN の Runtime Core、Box、トランスポート、セキュリティ基盤は
このリポジトリに含まない。W2IN は外部の公開規格・実行環境として参照する。

## パッケージ

| パッケージ | ID | バージョン | 状態 |
| --- | --- | --- | --- |
| VN | `dev.w2in.vn` | 1.0.1 | 署名付き正式版 |
| FX | `dev.w2in.fx` | 1.0.1 | 署名付き正式版 |

パッケージ ID は既存の公式 W2IN 版から変更していない。v0.2.3 以降は
`dev.w2in.pads` で署名する。秘密鍵はリポジトリ外で管理し、含めていない
（[`SIGNING.md`](SIGNING.md)）。未署名の開発用ビルドは `dist/dev/` に置く。

各パッケージには `LICENSE`、`NOTICE`、`THIRD_PARTY_NOTICES.md` を同梱する。
VN / FX のライセンス画面（VN: 設定 → ライセンス、FX: 設定 → 編集 →
ライセンス）から、パッケージ情報、帰属表示、Apache License 2.0 の全文を
オフラインで閲覧できる。

本家 Android アプリのアイコンを `assets/icon.png` として同梱し、manifest の
`icon` に指定している。アイコン表示には W2IN Box **beta.8 以降**が必要で、
beta.7 でもパッケージ自体は実行できる（[`docs/icon-migration.md`](docs/icon-migration.md)）。

## W2IN 参照バージョン（固定）

- リポジトリ: <https://github.com/KAKURITU-P/W2In>
- タグ / コミット: `spec-v1.0` / `e1abd50`（W2IN 1.0。パッケージ形式は 0.1、プロトコルは 1）
- 仕様: W2IN 1.0 / `specVersion` 0.1 / `protocolVersion` 1
- SDK: Runtime が `/__w2in/sdk.js` として配信するものを使用（同梱しない）
- Schema / 型定義: [`spec/w2in-0.1/`](spec/w2in-0.1/) に参照時点の
  `manifest.schema.json` と `w2in-sdk.d.ts` を保存

このほか、パッケージ形式は beta.8、ポインタ経路は beta.7 時点の実装で確認して
いる（いずれも後続で同一）。参照は資料ごとに記録し、単一の「最新版」に
揃えていない。

参照バージョンの詳細とライセンスは
[`docs/provenance.md`](docs/provenance.md) を参照。

## ビルド

必要: Python 3.11+。未署名ビルドは標準ライブラリのみ、署名付きビルドは
`cryptography`（[`requirements-signing.txt`](requirements-signing.txt)）。
Android SDK や Node.js は不要。

```powershell
# 開発用（未署名）
python tools/build_w2in.py packages/vn dist/dev/VN.w2in
python tools/build_w2in.py packages/fx dist/dev/FX.w2in

# 公式配布用（署名付き。鍵が無い/不一致なら失敗し、未署名へフォールバックしない）
python tools/build_release.py --key %USERPROFILE%/.w2in-pads/keys/dev.w2in.pads.private

python tools/inspect_w2in.py dist/VN.w2in
```

ビルドは決定的である（同じ入力と鍵から同じバイト列）。ZIP エントリは固定順・
1980-01-01 のタイムスタンプ、manifest はキーを辞書順に並べた安定 JSON、
`integrity.files` は全 content ファイルの SHA-256 を持つ。署名は manifest の
バイト列に対して Ed25519 で行い、`META-INF/publisher.json` と
`publisher.sig` を追加する。

`tools/build_w2in.py` は W2IN 0.1 の公開パッケージ形式を独自実装したもので、
Runtime Core を import しない。出力が W2IN 1.0（`spec-v1.0` / `e1abd50`）の
公式 `PackageReader` で読めること、署名が公式ツールとバイト単位で一致することは
移管時、v1.0.0 と v1.0.1 のリリース前に確認済み。

## テスト

```powershell
# モデルテスト（js2py が必要）
python tools/run_js_tests.py tests/vn_model.test.js tests/fx_model.test.js

# パッケージビルダーのテスト（署名を含む）
python -m unittest discover -s tests -p "test_*.py"

# i18n キーの抜け検査
python tools/check_i18n.py

# ブラウザ操作テスト
python verification/preview_server.py --port 8766
# http://localhost:8766/tests/interaction.test.html
```

ブラウザ操作テストはモック SDK 上で VN/FX の入力イベント列を検証する
（直近 34 件成功、[`tests/results.json`](tests/results.json)）。

## ディレクトリ

```
packages/vn, packages/fx   パッケージ本体（manifest + content + LICENSE/NOTICE）
tools/                     ビルダー、インスペクタ、テストランナー
tests/                     モデルテスト、ブラウザ操作テスト、ビルダーテスト
verification/              プレビュー用モック SDK、画面キャプチャ、比較画像
docs/                      移植・検証記録、来歴、帰属、ポインタ倍率、仕様確認事項
spec/w2in-0.1/             W2IN 参照スキーマと SDK 型定義（固定コミット）
signing/                   署名方針、公開鍵、鍵メタデータ（秘密鍵なし）
dist/                      署名付き配布用 .w2in と SHA256SUMS.txt
dist/dev/                  未署名の開発用 .w2in
```

## リリース・移行

- バージョンの軸（spec / protocol / Runtime / パッケージ / Release）:
  [`docs/versioning.md`](docs/versioning.md)
- 未署名版から署名付き版への移行:
  [`docs/migration-unsigned-to-signed.md`](docs/migration-unsigned-to-signed.md)
- W2IN 基盤への上書き更新要求:
  [`docs/change-request-w2in.md`](docs/change-request-w2in.md)
- v1.0.1 は v1.0.0 の保守リリース。v0.2.1 / v0.2.2 / v0.2.3 / v1.0.0 の Release は変更しない。
  リリースノートは [`docs/release-notes-v1.0.1.md`](docs/release-notes-v1.0.1.md)、
  v1.0.0 は [`docs/release-notes-v1.0.0.md`](docs/release-notes-v1.0.0.md)。

## データ互換性

- VN: 本家形式 `{app:"WingRDPad-VN", version:2, activePreset, presets}` と
  旧フラット形式。旧 W2IN 版の `vn.settings` を初回に新キーへ移行。
- FX: backup / selected / shared JSON、旧 `layouts` 形式、旧システムラベル。
  旧 W2IN 版の `fx.state` をそのまま読む。
- 既存利用者のプリセットは上書きしない。

## ポインタ移動量

W2IN `v0.1.0-beta.7`〜`beta.9` の LegacyTcpTransport は `pointer.move` の dx/dy を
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
