# W2In-Pads

[English](README.md) | [ポータル](https://kakuritu-p.github.io/W2IN-Family/)

VN / FX 用途向けの、すぐ使える W2IN Input パッケージです。パッケージをダウンロードして、W2IN 対応 Runtime に導入するだけで利用できます。

- **こんな用途に**: ビジュアルノベル向け操作や、カスタマイズ可能なパッド Input をすぐ使いたい方。
- **できること**: 署名済み VN/FX `.w2in` パッケージの入手、ID/バージョン確認、導入/検証手順の確認。

## はじめに

- **ダウンロード**: [最新リリース](https://github.com/KAKURITU-P/W2In-Pads/releases/latest)（`.w2in` パッケージ）
- **動作環境**: W2IN Input パッケージをインストール・実行できる W2IN Box / Runtime 環境（アイコン表示は W2IN Box beta.8 以降が必要。パッケージ自体は beta.7 でも実行可能）
- **ライセンス**: Apache License 2.0（各パッケージに LICENSE / NOTICE / THIRD_PARTY_NOTICES を同梱）

インストール前に、リリースページで署名/チェックサムを確認してください。

## 概要

W2In-Pads には、WingRDPad-VN / WingRDPad-FX の外観・操作感・入力挙動を忠実に再現する 2 つの W2IN Input パッケージが含まれます。W2IN の Runtime Core / Box / トランスポート / セキュリティ基盤は外部コンポーネントとして参照し、このリポジトリには含めません。

## パッケージ

| パッケージ | ID | バージョン | 状態 |
| --- | --- | --- | --- |
| VN | `dev.w2in.vn` | 1.0.1 | 署名済みリリースあり |
| FX | `dev.w2in.fx` | 1.0.1 | 署名済みリリースあり |

パッケージ ID は既存の W2IN 互換リリースから変更していません。`dev.w2in.pads` で署名した配布ビルドを公開し、秘密鍵はリポジトリ外で管理します（[SIGNING.md](SIGNING.md)）。未署名の開発ビルドは `dist/dev/` に置きます。

各パッケージには `LICENSE`、`NOTICE`、`THIRD_PARTY_NOTICES.md` を同梱します。VN / FX のライセンス画面（VN: 設定 > ライセンス、FX: 設定 > 編集 > ライセンス）からも、パッケージ内容、チェックサム、Apache License 2.0 本文を確認できます。

## ネイティブ版と W2IN 版の比較

ネイティブ版 WingRDPad から W2IN パッケージへの移行を検討する方向けに、左にネイティブ版、右に W2IN 版を並べています。どちらも同じ言語・テーマ・プリセット・主要なキー設定で撮影されています。

W2IN 版は、使い慣れた操作パネルの外観や配置をそのまま利用できることを目指しています。動作が細部まで完全に同一であることは保証しません。パッケージのドキュメントも確認し、お使いの Runtime で試してください。

### VN

| ネイティブ版（WingRDPad VN） | W2IN 版（W2In-Pads VN） |
| --- | --- |
| <img src="docs/images/vn-native.webp" alt="WingRDPad VN ネイティブ版" width="240"> | <img src="docs/images/vn-w2in.webp" alt="W2IN 版 VN パッケージ" width="240"> |

### FX

| ネイティブ版（WingRDPad FX） | W2IN 版（W2In-Pads FX） |
| --- | --- |
| <img src="docs/images/fx-native.webp" alt="WingRDPad FX ネイティブ版" width="240"> | <img src="docs/images/fx-w2in.webp" alt="W2IN 版 FX パッケージ" width="240"> |

## 互換性

| 項目 | 内容 |
| --- | --- |
| W2IN 参照 | [KAKURITU-P/W2In](https://github.com/KAKURITU-P/W2In)（`spec-v1.0` / `e1abd50`、W2IN 1.0 参照。詳細は [docs/versioning.md](docs/versioning.md)） |
| パッケージ形式 | `specVersion` 0.1 |
| セッションプロトコル | `protocolVersion` 1 |
| アイコン | manifest の `icon` が `assets/icon.png` を参照。表示には W2IN Box beta.8 以降が必要 |

## 使い方

1. リリースページから `.w2in` パッケージをダウンロードします。
2. W2IN Box / 対応 Runtime にインストール/取り込みます。
3. ホストアプリで VN または FX Input を選択して使用します。

VN/FX の挙動詳細や忠実移植メモは [docs/vn-fx-faithful-port.md](docs/vn-fx-faithful-port.md) と [CHANGELOG.md](CHANGELOG.md) を参照してください。

## セキュリティと制限

- **署名**: 公式配布パッケージは署名されます。秘密鍵や秘密情報はコミットせず、[SIGNING.md](SIGNING.md) に従ってください。
- **未署名からの移行**: 未署名パッケージを署名済みパッケージへ置き換える場合は、W2IN の移行手順が必要です（[docs/migration-unsigned-to-signed.md](docs/migration-unsigned-to-signed.md)）。
- **アイコン互換性**: 古い W2IN Box ではアイコンが表示されない場合がありますが、対応 Runtime でのパッケージ実行自体は妨げません。
- **挙動範囲**: このリポジトリは VN/FX Input の UI/挙動を提供します。ホスト/Runtime/セキュリティ挙動は W2IN Box/Runtime 側に依存します。

## 関連プロジェクト

- [W2IN Family ポータル](https://kakuritu-p.github.io/W2IN-Family/)
- [W2In](https://github.com/KAKURITU-P/W2In)
- [WingRDPad-VN](https://github.com/KAKURITU-P/WingRDPad-VN)
- [WingRDPad-FX](https://github.com/KAKURITU-P/WingRDPad-FX)

## ドキュメントと開発

- [docs/](docs/)
- [CHANGELOG.md](CHANGELOG.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- ローカル確認: `python tools/build_w2in.py packages/vn dist/dev/VN.w2in` と `python tools/inspect_w2in.py dist/VN.w2in`（署名付きビルドは [SIGNING.md](SIGNING.md) 参照）

## ライセンスと帰属

Apache License 2.0。[LICENSE](LICENSE)、[NOTICE](NOTICE)、[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を参照してください。
