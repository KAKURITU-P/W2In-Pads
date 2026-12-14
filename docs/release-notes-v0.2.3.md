# W2In-Pads v0.2.3

VN / FX パッケージに公式配布用の Ed25519 署名を追加した Pre-release です。
Package ID（`dev.w2in.vn` / `dev.w2in.fx`）は変更していません。

## 対応 Runtime

- **最低対応 Runtime: W2IN Box beta.7**（パッケージの読み込み・実行）
- **アイコン表示: W2IN Box beta.8 以上**
- 互換性確認: W2IN Box **beta.9**（`2b0fed6`）の公式 `PackageReader` でも
  VN/FX の署名を検証済み
- 仕様: W2IN 0.1 / `specVersion` 0.1 / `protocolVersion` 1
- W2IN Box: <https://github.com/KAKURITU-P/W2In/releases>

## 署名

- 鍵 ID: `dev.w2in.pads`（既存の公式配布鍵。再生成していません）
- 公開鍵 SHA-256:
  `e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d`
- 方式: `manifest.json` のバイト列に対する Ed25519。
  `META-INF/publisher.json` と `META-INF/publisher.sig` を含みます。
- 署名は配布元の継続性と改変検出のためで、パッケージの安全性そのものを
  保証するものではありません。

## 未署名版からの移行（重要）

v0.2.1 / v0.2.2 は未署名です。署名付き版は **新しい信頼主体** として扱われ、
W2IN Box での**再承認**が必要です。

1. 更新前にプリセットをバックアップする。
   - VN: 設定 →「エクスポート」→「すべてコピー」または「ファイル保存」
   - FX: 設定（編集モード）→「編集」→「JSONバックアップ / 共有」→
     「全プリセットを保存」
2. v0.2.3 を取り込み、署名者 `dev.w2in.pads` と鍵指紋を確認して再承認する。
3. プリセットが引き継がれない場合は、保存した JSON をインポートする。
   - VN: 設定 →「インポート」
   - FX: 編集 →「全プリセットを復元」/「共有用JSONを取り込み」
4. 新しい版でデータを確認するまで、旧版のデータを削除しない。

未署名版のインストール ID と署名付き版のストレージ識別子は異なる可能性が
あります。利用者の承認なしにデータを移行・削除しません。詳細は
`docs/migration-unsigned-to-signed.md`。

## 成果物

| Asset | サイズ | SHA-256 |
| --- | --- | --- |
| `VN.w2in` | 45,201 bytes | `398f001d982eb15e40be01f7659dd42013dad1cbb8c7fe0beddd02f45e1ca9f7` |
| `FX.w2in` | 43,086 bytes | `9a318eac7404885de29819f5b30bce8d98c60ddc55c1e9c22cdc2e555b4cdcd5` |

`SHA256SUMS.txt` に同じ値を記載しています。

## 未検証・残存差異

- **物理端末（LG WING）での署名付きパッケージの取り込み、アイコン表示、
  承認 UI、未署名版からのデータ移行は未検証です。** 代表者が実機試験を行う。
- W2IN の上書き更新機構は基盤側で実装中で、自動更新・ダウングレード警告は
  まだ実機確認していません。
- 実 RDP セッションへの最終入力注入、全操作の完全互換、実機の
  SAF / クリップボード / 触覚も未確認です。完全移植済みとは表現しません。
- 既存 v0.2.1 / v0.2.2 Release は変更していません。

## English

W2In-Pads v0.2.3 adds an official Ed25519 package signature to VN/FX. Package
IDs are unchanged.

- **Minimum runtime: W2IN Box beta.7** (load/execute). **Icon display: beta.8+.**
  Compatibility was also verified with the official **beta.9** PackageReader.
- Signed with the existing official key `dev.w2in.pads` (not regenerated).
  Public-key SHA-256:
  `e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d`.
- **Migration:** v0.2.1/v0.2.2 were unsigned. The signed build is a new trust
  identity and requires re-approval in W2IN Box. Export presets as JSON first
  (VN: Settings → Export; FX: Edit → JSON backup → Backup all presets), approve
  the signed package, and import the JSON if the data is not carried over.
  Do not delete old data until the new version is verified. The unsigned
  install ID and the signed storage namespace may differ.
- Assets: `VN.w2in` 45,201 bytes `398f001d…`; `FX.w2in` 43,086 bytes
  `9a318eac…`; `SHA256SUMS.txt`.
- **Not verified on a physical device:** import/approval UI, icon display,
  preset migration, downgrade warning, final RDP input injection, full control
  parity. The representative will run the device tests. This is not claimed to
  be a complete port.
- The existing v0.2.1 and v0.2.2 releases are unchanged.
