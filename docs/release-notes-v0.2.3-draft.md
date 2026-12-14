# W2In-Pads v0.2.3 (draft, not released)

> 署名付き Release の下書き。既存利用者の移行方針と W2IN 基盤の上書き更新仕様を
> 確認するまで公開しない。

## 日本語

W2In-Pads v0.2.3 は、VN / FX パッケージに公式配布用の Ed25519 署名を追加する
更新です。Package ID（`dev.w2in.vn` / `dev.w2in.fx`）は変更しません。

- 署名鍵: `dev.w2in.pads`
- 公開鍵 SHA-256:
  `e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d`
- 署名方式: W2IN 0.1 の `META-INF/publisher.json` + `publisher.sig`
  （manifest.json のバイト列に対する Ed25519）
- 最低対応 Runtime: beta.7（実行）。アイコン表示は beta.8 以上。
- 未署名版から署名付き版への変更は新しい信頼主体への移行であり、
  W2IN Box での再承認が必要です。プリセットは更新前に JSON エクスポートし、
  必要なら新版へインポートしてください
  （`docs/migration-unsigned-to-signed.md`）。
- 署名付き v0.2.3 の Release はまだ公開していません。

## English

W2In-Pads v0.2.3 adds an official Ed25519 package signature to VN/FX. Package
IDs remain `dev.w2in.vn` and `dev.w2in.fx`.

- Key: `dev.w2in.pads`
- Public-key SHA-256:
  `e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d`
- Signature: W2IN 0.1 `META-INF/publisher.json` + `publisher.sig` (Ed25519 over
  the manifest.json bytes).
- Minimum runtime: beta.7 for execution; beta.8+ for icon display.
- Moving from an unsigned build to a signed build is a new trust identity and
  requires re-approval in W2IN Box. Export presets as JSON before updating and
  import them into the new version if needed.
- The signed v0.2.3 release is not published yet.
