# 来歴と参照バージョン

## このリポジトリ

- 名前: W2In-Pads
- 目的: W2IN 向け VN / FX Input パッケージの独立開発
- 移管元: W2IN `feature/vn-fx-faithful-port` / コミット
  `402ecc2`（2026-12-14、「Faithful VN/FX 0.2.0 ports with verification
  evidence」）
- W2IN 本体（Box、Runtime Core、transport、app）は含まない。

## 移植元

| プロジェクト | リポジトリ | 参照 | ライセンス |
| --- | --- | --- | --- |
| WingRDPad-VN | `KAKURITU-P/WingRDPad-VN` | `V1.0.1-9-g968e1d9` / `968e1d93f86d9c2d5ed87f0c5b4ce89f8610caf6`（2026-12-08） | Apache-2.0 |
| WingRDPad-FX | `KAKURITU-P/WingRDPad-FX` | `V1.0.1` / `4bc5e1a3995fdd71cb464af57825a8e0a2b3323b`（2026-12-09） | Apache-2.0 |

Android パッケージ ID は VN `com.kakuritu.wingrdpad.vn`、
FX `com.kakuritu.wingrdpad.vol2`。

## 実行環境・規格の参照

W2IN の参照は 1 つのバージョンに揃えず、資料ごとの実際の由来を記録する。

| 対象 | 参照 | 用途 |
| --- | --- | --- |
| W2IN 仕様・schema・SDK 型定義 | `spec-v1.0` / `e1abd50`（W2IN 1.0） | `spec/w2in-0.1/` の参照コピー（manifest schema / w2in-sdk.d.ts） |
| W2IN パッケージ形式・アイコン検証 | `v0.1.0-beta.8` / `9b921d2` | `tools/build_w2in.py` の独立実装。W2IN 1.0 でもパッケージ形式は 0.1 のまま |
| W2IN ポインタ経路 | `v0.1.0-beta.7` / `f933ebd` | `pointer.move` の倍率確認。beta.8 / beta.9 / W2IN 1.0 でも同一（`e1abd50` の実装を確認） |
| WingRDP Display | `v1.4.2` / `f2656aa` | TCP 入力プロトコル、`SENSITIVITY = 2` の確認 |

W2IN の SDK は実行時に `/__w2in/sdk.js` として配信される。このリポジトリには
SDK 本体を含めず、公開型定義と manifest schema のみ
[`../spec/w2in-0.1/`](../spec/w2in-0.1/) に固定参照として保存している。

## 本家キャプチャ

`verification/upstream/upstream-vn-main.png` と `upstream-fx-main.png` は、
W2IN リポジトリに保存されていた Sony G8341（1080×1920）の本家 APK 画面と
UI XML である。比較のためだけに保持し、改変していない。密度 2.6875 は
UI XML の固定 dp 値（32 dp の接続ドット = 86 px など）から推定した。

## バージョン履歴

| バージョン | 内容 |
| --- | --- |
| 0.2.0 | W2IN の既存 VN/FX を本家ソースから忠実移植し直した版（移管元） |
| 0.2.1 | ポインタ移動量の再評価。legacy adapter は dx を倍化しないため、パッケージ側の 1/2 補正を 1.0 に修正（`docs/pointer-scaling.md`） |
| 0.2.2 | 本家アイコンを `assets/icon.png` として追加し、manifest の `icon` に指定（W2IN beta.8 の PackageReader で検証、beta.7 でも実行可能。`docs/icon-migration.md`） |
| 0.2.3 | 公式配布鍵 `dev.w2in.pads` による Ed25519 署名を追加（Pre-release）。`SIGNING.md`, `docs/versioning.md`, `docs/migration-unsigned-to-signed.md` |
| 1.0.0 | 初の正式版。VN / FX のライセンス画面を整理・統一し、`LICENSE` / `NOTICE` / `THIRD_PARTY_NOTICES.md` を各パッケージに同梱。開発者表記を KAKURITU-P に整理（パッケージ ID・署名者・署名鍵は不変）。`docs/release-notes-v1.0.0.md` |
| 1.0.1 | 保守リリース。VN の設定画面はみ出し、pointercancel、pointer ID、ライフサイクル、FX の割り当て余白、入力ライフサイクル、リサイズ、ストレージ失敗を修正。W2IN 1.0 を参照規格に更新。`docs/release-notes-v1.0.1.md` |
