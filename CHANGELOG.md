# Changelog

## 1.0.1 - 2026-12-16（保守リリース）

- VN のキー割り当て設定画面で、文字入力欄が右にはみ出す問題を修正（VN-01）。
  `input[type="text"]` と `.slot-text` の詳細度競合を `input.slot-text` で解消し、
  プルダウンと入力欄の左右端を一致させた。
- VN のバックログで `pointercancel` がタップ／フリックとして送信される問題を
  修正（VN-02）。キャンセル時は操作状態だけを解除する。
- VN のセーブ／ロード長押し、オート、送り、バックログで、開始した pointer ID
  以外の up / move / cancel が操作を確定・解除しないようにした（VN-03）。
- VN の非表示化、blur、モード切替、設定画面、切断、権限剥奪、Runtime の
  `input.released` で、長押し・rAF・タイマー・押下表示・トラックパッドの
  ジェスチャーを安全に終了するようにした（VN-04）。Runtime が解放済みの入力を
  再送しない。
- FX の割り当てダイアログで、`input[type="text"]` の margin が `.assign-row input`
  より優先される問題を修正（FX-01）。
- FX の pointercancel / lostpointercapture / 非表示化 / blur / 切断 / 権限剥奪 /
  Runtime の `input.released` / 編集モード遷移で、ドラッグ・クリックボタン保持・
  慣性スクロール・タイマーを終了するようにした（FX-02）。
- FX で操作中に viewport / Canvas がリサイズされた場合、旧座標系の移動量を
  計算せず操作をキャンセルするようにした（FX-03）。
- FX のストレージ読み込み失敗を「保存データなし」と区別し、既定値で既存データを
  上書きしないようにした（FX-04）。VN の読み込み失敗も同様に扱う。
- VN / FX の保存失敗をトーストで通知するようにした。成功時の通知は増やしていない。
- W2IN 1.0（`spec-v1.0` / `e1abd50`）を参照規格とし、`spec/w2in-0.1/` の
  manifest schema と SDK 型定義を更新した。`specVersion` 0.1、
  `protocolVersion` 1 は変更していない。
- 回帰テストを追加（設定画面の幅、バックログのキャンセル、複数指、長押し、
  ライフサイクル、リサイズ、ストレージ失敗、FX の割り当てダイアログ）。
- 入力モデル・通信処理・操作体系の再設計は行っていない。

## 1.0.0 - 2026-12-15（初の正式版）

- VN / FX パッケージを `1.0.0` に更新。初の Stable Release。
- VN のライセンス画面を整理し、FX に同等のライセンス画面を追加した。
  パッケージ名・バージョン・開発者・本体ライセンス・著作権・移植元・
  直接再利用した素材・NOTICE・Apache License 2.0 全文・原本リポジトリ参照を
  日英で表示し、長文はダイアログ内でスクロールできる。
- `LICENSE`（Apache-2.0 全文）、`NOTICE`、`THIRD_PARTY_NOTICES.md` を
  VN / FX の各 `.w2in` に同梱。画面表示と同梱文書は
  `tools/generate_license_data.py` で同じ原文から生成・照合する。
- 帰属表示を整理し、W2IN の参照バージョンを資料ごとに記録した
  （SDK 型定義・schema コピーは beta.9、パッケージ形式の確認は beta.8、
  ポインタ経路の確認は beta.7）。[`docs/attribution.md`](docs/attribution.md)
- manifest の publisher / developer 名を `KAKURITU-P` に整理した。
  パッケージ ID（`dev.w2in.vn` / `dev.w2in.fx`）、署名者 ID
  （`dev.w2in.pads`）、署名鍵、保存データ形式は変更していない。
- 入力モデル、通信処理、VN / FX の操作体系・外観は変更していない。
- W2IN の `specVersion` 0.1 と `protocolVersion` 1 は変更していない。
- v0.2.1 / v0.2.2 / v0.2.3 の Release と成果物は変更しない。

## 0.2.3 - Pre-release（公開済み）

- 公式配布用 Ed25519 鍵 `dev.w2in.pads` を用意し、VN/FX を署名付きでビルド
  （公開鍵指紋は `SIGNING.md`）。
- `tools/build_w2in.py` に `--key` / `--key-id`、`META-INF/publisher.json`、
  `publisher.sig`、署名検証を追加。鍵指定の欠落・不一致・署名失敗時は
  未署名へフォールバックせず停止する。
- `tools/build_release.py` を追加。ピン留めした公開鍵指紋と照合し、
  VN/FX と `SHA256SUMS.txt` を生成する。
- W2IN `v0.1.0-beta.8` / `v0.1.0-beta.9` の公式 `PackageReader` で署名を検証。
  公式ツールと manifest・署名・publisher.json がバイト単位で一致することを確認。
- バージョン管理、未署名→署名付き移行、基盤への変更要求を文書化。
- v0.2.1 / v0.2.2 の Release は変更しない。

## 0.2.2 - 2026-12-14（公開済み）

- VN/FX に本家 Android アプリのアイコンを `assets/icon.png` として追加
  （256×256 PNG、VN 19,460 bytes、FX 19,086 bytes）。出典・合成方法・
  比較画像・SHA-256 は [`docs/icon-migration.md`](docs/icon-migration.md)。
- Manifest に `"icon": "assets/icon.png"` を追加（W2IN `v0.1.0-beta.8` /
  `9b921d2` の `ManifestParser`、JSON Schema、`PackageReader` に準拠）。
- W2IN Box beta.8 の公式 Runtime Core で VN/FX の読み込みを確認。
  beta.7 でも読み込み・実行可能だが、アイコンは表示されない
  （アイコン表示の最低 Runtime は beta.8）。
- 画面・機能・保存データ・権限・ポインタ倍率は変更なし。
- 公開済み v0.2.1 Release の成果物は変更しない。

## 0.2.1 - 2026-12-14

- ポインタ移動量を再評価し、パッケージ側の 1/2 補正を 1.0 に修正した。
  W2IN `v0.1.0-beta.7` の LegacyTcpTransport は `pointer.move` の dx/dy を
  変更せず、WingRDP Display が `SENSITIVITY = 2` を適用するため。
  `docs/04-protocol.md` の `dx*2` 記述との矛盾は
  `docs/pointer-scaling.md` に記録した。
- W2In-Pads へ移管。W2IN 本体から独立したリポジトリ構成にした。
- W2IN に依存しない決定的パッケージビルダー
  `tools/build_w2in.py` とインスペクタを追加。
- ブラウザ操作テストを 19 件に拡張（VN: プリセット UI、自然スクロール、
  バックログ下フリック、長押しキャンセル。FX: タップ、2 本指タップ、
  420 ms 長押し、慣性スクロール）。
- W2IN 参照 `v0.1.0-beta.7` を固定し、manifest schema と SDK 型定義を
  `spec/w2in-0.1/` に保存。
- VN の JSON 取込で `ext` を org.json の `optBoolean` と同じ規則
  （boolean または文字列 "true" のみ true）で解釈するよう修正。

## 0.2.0 - 2026-12-14

- WingRDPad-VN `V1.0.1-9-g968e1d9` と WingRDPad-FX `V1.0.1` を基に、
  VN/FX を本家ソースから忠実に移植し直した。
- VN: MainActivity の寸法、550 ms 長押し、バックログ、トラックパッド、
  プリセット、本家 JSON、日英・明暗テーマ。
- FX: Canvas の 20×24 グリッド、システム行、パレット、live snap、
  3 エントリ割り当て、トラックパッド＋スクロール帯、backup/selected/shared JSON。
- 本家画像との比較（VN 暗色: 近接率 95.5%、FX: 98.7%）。
