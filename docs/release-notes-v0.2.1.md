# W2In-Pads v0.2.1 — Initial Preview

W2In-Pads として初回の独立リリースです。WingRDPad-VN / WingRDPad-FX の W2IN
移植を、本家ソースに基づいて忠実に再構築した、実機評価用のプレビューです。
新機能の追加ではなく、現在の移植成果を LG WING 実機で評価できる状態で
配布することを目的としています。

W2In-Pads is released independently for the first time. This is a preview for
device evaluation: a faithful W2IN re-port of WingRDPad-VN / WingRDPad-FX based
on the upstream sources, not a feature release.

## 含まれるもの / Contents

- `VN.w2in`（`dev.w2in.vn` 0.2.1）
- `FX.w2in`（`dev.w2in.fx` 0.2.1）
- `SHA256SUMS.txt`

主な内容 / Highlights:

- 本家 WingRDPad-VN / WingRDPad-FX を基にした忠実な再移植。
  Faithful re-port based on the upstream applications.
- 本家に存在しない常設デバッグ UI（開発者ログ、権限一覧、プロトコル表示など）を
  含まない。No persistent debug UI that the upstream apps do not have.
- 外観・操作体系・プリセット互換性の改善。
  Improved appearance, interaction model and preset compatibility.
- ポインタ移動量の補正倍率を 1.0 に修正。W2IN `v0.1.0-beta.7` の legacy TCP
  adapter は `pointer.move` の dx/dy を倍化せず、WingRDP Display が
  `SENSITIVITY = 2` を適用するため。
  Pointer scale corrected to 1.0: the pinned legacy TCP adapter forwards the
  delta unchanged and WingRDP Display applies its own x2 sensitivity.

## 対応環境 / Requirements

- W2IN 0.1（`specVersion` 0.1、`protocolVersion` 1）
- 参照 Runtime: **W2IN `v0.1.0-beta.7`**（`f933ebd39fa0cfd1e06c7cb9bc565d59e8136a6e`）
- W2IN Box の入手先 / W2IN Box downloads:
  <https://github.com/KAKURITU-P/W2In/releases>

上記 Runtime で仕様互換性を確認しています。将来の W2IN バージョンでは
挙動が変わる可能性があります。
Verified against the pinned runtime; later W2IN versions may behave differently.

## 取り込み方法 / Import

1. W2IN Box を起動し、WingRDP Display に接続できる状態にする。
   Start W2IN Box and make WingRDP Display reachable.
2. 管理画面（Back で開く）から **Import .w2in** を選ぶ。
   Open management with Back and choose **Import .w2in**.
3. `VN.w2in` または `FX.w2in` を選ぶ。
   Select `VN.w2in` or `FX.w2in`.
4. 権限の説明を確認して承認し、パッケージを実行する。
   Review the permissions, approve them, and run the package.

詳細は W2IN の README を参照してください。
See the W2IN README for details.

## 署名について（重要） / Signing (important)

- この `.w2in` は **未署名の評価用ビルド** です。既存の公式署名鍵の秘密鍵は
  利用できません。
  The `.w2in` files are **unsigned evaluation builds**; the official signing
  private key is not available.
- パッケージ ID（`dev.w2in.vn` / `dev.w2in.fx`）と publisher は既存版から
  維持しています。新しい鍵で既存公式パッケージの署名を代替するものでは
  ありません。
  Package IDs and publisher metadata are kept from the existing packages.
  This does not replace the official signatures with a different key.
- 未署名パッケージの取り込みには Runtime の明示的な承認が必要です。
  The runtime requires explicit user approval for unsigned packages.
- 既存の署名済み VN/FX がインストールされている場合、直接更新できないことが
  あります。その場合は Runtime の表示に従ってください。署名確認や承認手続きを
  迂回しないでください。
  Existing signed VN/FX installations may not be directly updatable. Follow
  the runtime's prompts and do not bypass signature checks or approval.
- 秘密鍵はリポジトリにも Release にも含まれません。
  No private key is included in the repository or the release.

## 実機検証状況 / Verification status

このリリースは LG WING 実機での受入試験に使用するものです。
以下の項目は**まだ確認していません**。
This release is intended for acceptance testing on an LG WING. The following
are **not yet verified**:

- LG WING 実機（W2IN Box + WingRDP Display の組み合わせ）
- 実 RDP セッションへの最終入力注入
- 全画面・全操作の完全互換
- 実機の SAF / クリップボード / 触覚
- 3 本指以上のポインタ端条件などの WebView 固有の挙動

自動テストはモデルテスト（VN/FX）、ビルダーテスト 5 件、ブラウザ操作テスト
19 件が成功しています。本家画像との近接率は VN 暗色 95.5%、FX 98.7% です。
これらは完全互換の証明ではありません。
Automated tests pass: VN/FX model tests, 5 builder tests and 19 browser
interaction tests. Proximity to the upstream captures is 95.5% for VN (dark)
and 98.7% for FX. This is not proof of complete compatibility.

**完全移植済みとは表現しません。**
This is not claimed to be a complete port.
