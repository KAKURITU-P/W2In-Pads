# Signing policy

W2In-Pads の `.w2in` パッケージ署名の方針。秘密鍵はこのリポジトリに含まない。

## 1. 鍵の調査結果

- VN/FX の既存配布物（v0.2.1, v0.2.2）は**未署名**である。公式の VN/FX 配布鍵は
  存在しなかった。
- W2IN リポジトリの `tools/keys/dev.w2in.reference.public` は**開発用の参照鍵**で
  あり、公式配布鍵ではない。流用しない。
- W2IN Box の APK 署名鍵（RSA、`docs/13-release-signing.md`）は別物であり、
  流用しない。
- `signing/dev.w2in.reference.public` は経緯参照用に残しているだけで、
  W2In-Pads の署名には使わない。

## 2. 公式パッケージ署名鍵

| 項目 | 値 |
| --- | --- |
| keyId | `dev.w2in.pads` |
| アルゴリズム | Ed25519（W2IN 0.1 の `META-INF/publisher.json` / `publisher.sig`） |
| 公開鍵（Base64, 32 bytes） | `zrErjR9Doi889ngh1D6tvBQC0RWJ4MMs+PHm78IQF0E=` |
| 公開鍵 SHA-256 | `e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d` |
| 署名対象 | パッケージ内 `manifest.json` のバイト列 |
| 公開情報 | `signing/dev.w2in.pads.json`, `signing/dev.w2in.pads.public` |

この鍵は 2026-12-14 に W2IN 公式ツール（`keygen`、`v0.1.0-beta.8`）で生成した。
ビルドのたびに再生成しない。`tools/build_release.py` は
`signing/dev.w2in.pads.json` の指紋と一致しない鍵を拒否する。

## 3. 秘密鍵の管理

- 保存先: 署名ワークステーションの `%USERPROFILE%\.w2in-pads\keys\dev.w2in.pads.private`
  （リポジトリ外）。ACL は継承を無効化し、署名者のユーザーアカウントのみに制限。
- Git、Release 添付、ログ、チャット、ドキュメントへ出力しない。
- バックアップ: 代表者が暗号化されたオフライン媒体またはパスワード管理サービスへ
  複製し、アクセスを制限する。リポジトリやビルド成果物には含めない。
- 紛失した場合、同じ鍵での更新はできない。新しい鍵は別の信頼主体として
  利用者の再承認が必要になる。
- 鍵の引き継ぎは代表者へ、秘密鍵のファイルそのものを安全な経路で渡す。
  この文書には秘密鍵も seed も記載しない。

## 4. 検証方法

```powershell
python tools/inspect_w2in.py dist/VN.w2in
python tools/inspect_w2in.py dist/FX.w2in
```

表示される `signature: present=true verified=true keyId=dev.w2in.pads` と
`key sha256: e03a55d8...` を確認する。`verified=true` は同梱公開鍵に対する
自己整合性であり、発行者の信頼性は W2IN Box の承認（TOFU）が決める。

W2IN Box の承認画面でも署名鍵の指紋を確認できる。指紋が変わった場合は
更新ではなく新しい信頼主体として再承認される。

## 5. ビルド

```powershell
# 開発用（未署名）
python tools/build_w2in.py packages/vn dist/dev/VN.w2in
python tools/build_w2in.py packages/fx dist/dev/FX.w2in

# 公式配布用（署名。鍵が無い/不一致なら失敗し、未署名へフォールバックしない）
python tools/build_release.py --key %USERPROFILE%/.w2in-pads/keys/dev.w2in.pads.private
```

署名付きビルドには `cryptography` が必要（`requirements-signing.txt`）。
未署名ビルドは Python 標準ライブラリだけで動く。

## 6. リリース手順

1. `packages/*/manifest.json` のバージョンを更新する（[`docs/versioning.md`](../docs/versioning.md)）。
2. `python -m unittest discover -s tests -p "test_*.py"` とブラウザ操作テストを実行する。
3. `tools/build_release.py` で VN/FX と `SHA256SUMS.txt` を生成する。
4. W2IN Box の公式 `PackageReader` で両方を検証する。
5. `docs/migration-unsigned-to-signed.md` の移行手順を確認する。
6. 承認後に Release を作成する。同一バージョンの公開済み成果物は差し替えない。

## 7. 限界

署名は配布元の継続性と改変検出のためのものであり、パッケージの安全性を
保証しない。W2IN Box の権限承認と実行時サンドボックスが別に必要である。
