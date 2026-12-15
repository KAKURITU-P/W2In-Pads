# バージョン管理

同じ「バージョン」でも複数の軸がある。混同しない。

## 1. 現在の値

| 軸 | 現在の値 | 所有者 |
| --- | --- | --- |
| W2IN `specVersion` | `0.1` | W2IN 仕様（パッケージ形式） |
| W2IN `protocolVersion` | `1`（manifest `protocol: 1..1`） | W2IN 仕様（セッション） |
| W2IN 規格 | `1.0`（`spec-v1.0` / `e1abd50`） | W2IN |
| SDK バージョン | `0.1`（Runtime が配信） | W2IN |
| 参照 Runtime | W2IN 1.0（`spec-v1.0` / `e1abd50`） | W2IN |
| 最低対応 Runtime（実行） | `v0.1.0-beta.7` | W2In-Pads の検証範囲 |
| 最低対応 Runtime（アイコン表示） | `v0.1.0-beta.8` | W2In-Pads の検証範囲 |
| VN パッケージ | `1.0.1` | `packages/vn/manifest.json` |
| FX パッケージ | `1.0.1` | `packages/fx/manifest.json` |
| W2In-Pads Release | `1.0.1`（正式版） | Git タグ / GitHub Release |
| 署名の信頼状態 | `dev.w2in.pads` で署名済み（0.2.3 から） | `SIGNING.md` |

W2IN Box のバージョン（例 `v0.1.0-beta.8`）は Runtime のものであり、
パッケージのバージョンではない。

## 2. SemVer

パッケージの `version` は `MAJOR.MINOR.PATCH`（`-pre` / `+build` 可）。

- **MAJOR**: 既存の保存データ・プリセット・操作仕様と互換でない変更。
- **MINOR**: 後方互換な機能追加・操作改善。
- **PATCH**: 後方互換な修正、表示・アイコン・署名状態の変更。

VN と FX は独立してバージョンを上げられる。`packages/vn/manifest.json` と
`packages/fx/manifest.json` は別々に管理する。現段階では同時 Release も可。

W2In-Pads の Release バージョン（Git タグ）はリポジトリ全体の配布単位である。
パッケージバージョンと一致させる必要はないが、両方を含む Release では
対応表を Release Notes に書く。

## 3. 不変性

- 一度公開したバージョンの `.w2in` を同じバージョン番号で差し替えない。
- 署名・内容・アイコンなどが変わったら必ず PATCH 以上を上げる。
- v0.2.1 / v0.2.2 / v0.2.3 の Release 成果物は変更しない。
- 未署名から署名付きへの変更は信頼状態の変更なので、v0.2.2 の上書きではなく
  v0.2.3 とする。

## 4. 更新手順

1. 変更内容に応じて VN/FX の manifest `version` を更新する。
2. `CHANGELOG.md` に追記する。
3. 未署名の開発ビルドと、署名付き配布ビルドを再生成する
   （`SIGNING.md` のコマンド）。
4. すべてのテストと W2IN 公式 `PackageReader` で検証する。
5. 承認後に Git タグと Release を作成する。タグはパッケージを含むコミットを指す。

## 5. Runtime 互換性

- W2IN 1.0（`spec-v1.0` / `e1abd50`）を参照規格とする。パッケージ形式は 0.1、
  セッションプロトコルは 1 のまま。
- `v0.1.0-beta.7`: パッケージの読み込み・実行を確認（アイコンは非表示）。
- `v0.1.0-beta.8`: アイコンの検証・表示に対応。
- 署名付きパッケージの上書き更新は、W2IN 基盤側の更新機構の実装待ち。
  それまでは手動の再承認・データ移行が必要
  （[`migration-unsigned-to-signed.md`](migration-unsigned-to-signed.md)）。
