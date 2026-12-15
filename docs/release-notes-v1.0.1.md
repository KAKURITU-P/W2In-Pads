# W2In-Pads v1.0.1

v1.0.0 の保守リリース。独立コードレビューと実機使用で指摘された描画・入力
ライフサイクル・ストレージ処理の問題を修正した。UI の全面刷新、機能追加、
入力モデルの再設計は行っていない。パッケージ ID（`dev.w2in.vn` /
`dev.w2in.fx`）、署名者（`dev.w2in.pads`）、署名鍵、保存データ形式は
v1.0.0 から変更していない。

## 修正内容

### VN

- **VN-01 設定画面のはみ出し**: `input[type="text"]` の `width: 100%` が
  `.slot-text` の `width: calc(100% - 34px)` を詳細度で上書きしていた。
  `input.slot-text` に変更し、プルダウンと文字入力欄の左右端を一致させた。
  `select` に `min-width: 0` を追加し、Flexbox の最小幅でもはみ出さない。
- **VN-02 バックログのキャンセル**: `pointercancel` /
  `lostpointercapture` ではタップ・フリック・ホイールを送信せず、操作状態
  だけを解除するようにした。
- **VN-03 pointer ID**: セーブ／ロードの長押し、オート、送り、バックログで
  開始した pointer ID を記録し、別の指の `pointerup` / `pointermove` /
  `pointercancel` では確定・解除しないようにした。
- **VN-04 ライフサイクル**: 非表示化、blur、ページ離脱、モード切替、設定画面、
  切断、権限剥奪、Runtime の `input.released` で、長押し、`requestAnimationFrame`、
  タイマー、押下表示、pointer capture、トラックパッドのジェスチャーを終了する。
  Runtime が解放済みの入力には button up を再送しない。

### FX

- **FX-01 割り当てダイアログの余白**: `.dialog input[type="text"]` の margin が
  `.assign-row input` より優先されていた。`.assign-row input[type="text"]` に
  変更し、狭い表示領域でも入力欄が行とダイアログ内に収まることを確認した。
- **FX-02 入力ライフサイクル**: `pointercancel` / `lostpointercapture`、非表示化、
  blur、切断、権限剥奪、Runtime の `input.released`、編集モード遷移で、
  ドラッグ、クリックボタン保持、慣性スクロール、タイマーを終了する。
- **FX-03 リサイズ**: 操作中に viewport / Canvas が変わった場合は、旧座標系で
  移動量を計算せず操作をキャンセルし、ドラッグ中の部品は元の位置へ戻す。
- **FX-04 ストレージ読み込み失敗**: 読み込み失敗と「保存データなし」を区別し、
  失敗時に既定値で既存データを上書きしない。VN の読み込み失敗も同様に扱う。

### 共通

- **保存失敗**: 設定・プリセットの保存に失敗した場合だけトーストで通知する。
  成功時の通知は増やしていない。
- **拡張スキャンコード**: 内部モデルの `ext` は既存 JSON の読み込み・出力で
  保持されることをモデルテストで確認した。W2IN 1.0 SDK の `extended` 引数は
  現状のパッケージでは使っておらず、SDK の E0 自動判定に委ねている。これは
  確定した不具合ではなく、残存課題として記録する。

## W2IN 参照

- 正式規格: W2IN 1.0（`spec-v1.0` / `e1abd50`）
- パッケージ形式: 0.1（manifest `specVersion: "0.1"`）
- セッションプロトコル: 1（manifest `protocol: {min: 1, max: 1}`）
- `spec/w2in-0.1/` の manifest schema と SDK 型定義を W2IN 1.0 のものに更新した。
- 規格変更、Runtime 変更、SDK の独自実装は行っていない。

## 維持したもの

- VN: 画面構成、550 ms 長押し Save / Load、Forward / Backlog、Trackpad、
  キー割り当て、プリセット、JSON 入出力。
- FX: 20×24 グリッド、操作画面と編集画面、パーツ配置・移動・削除、
  キー割り当て、Trackpad、プリセット、既存 JSON との互換性。
- パッケージ ID、署名者、既存 Ed25519 鍵、W2IN `specVersion` 0.1 /
  `protocolVersion` 1。

## 検証

- Python テスト: 25 tests OK（公式 manifest Schema 検証、ライセンス同梱、
  署名継続性、決定的ビルドを含む）。
- ブラウザ操作テスト: 34 passed / 0 failed。**モック SDK** 上の確認で、
  実 W2IN Runtime ではない。
  - 設定画面の幅（393×451、320×400、700×360、日英、明暗）
  - セーブ／ロード長押しの成立・キャンセル・別指・Runtime 解放
  - バックログのタップ・フリック・キャンセル・別指
  - 同一ボタンへの複数指
  - タッチパッドの移動・クリック・長押し・2 本指スクロール
  - FX の慣性スクロール停止、リサイズ時のキャンセル、ドラッグの復元
  - VN / FX のストレージ読み込み失敗時のデータ保全、保存失敗の通知
  - プリセット・JSON 互換性
- W2IN 公式 `PackageReader`（W2IN 1.0 `e1abd50` の `runtime-core` を一時
  コピーでビルド）: VN / FX とも読み込み成功。manifest、integrity、Ed25519
  署名、署名者 ID、公開鍵指紋、SHA-256 を確認。
- 公式 manifest Schema（W2IN 1.0）による検証: VN / FX とも成功。
- 署名: `keyId=dev.w2in.pads`、公開鍵 SHA-256
  `e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d`
  （v0.2.3 / v1.0.0 と同一）。
- 同一入力からのビルドが同一バイト列になること（決定的ビルド）を確認。

## 未検証・残存課題

- 実機（LG WING / WSA）での表示、IME 表示中の操作、SAF、クリップボード、
  触覚、RDP セッションへの最終入力注入は未検証。
- W2IN Box への取り込み、v1.0.0 からの上書き更新、データ引き継ぎ、
  ダウングレード警告は未検証。
- W2IN 1.0 Runtime 上での実行は未検証（公式 PackageReader とモック SDK まで）。
- 内部 `ext` を SDK の `extended` 引数へ明示的に渡す経路は未実装。
- 完全な本家互換は主張しない。

## 成果物

| Asset | サイズ | SHA-256 |
| --- | --- | --- |
| `VN.w2in` | 60,017 bytes | `df86c0f16f79161a2238289afc542e24fb6004ce1c204c9207b52683c9e7e5ea` |
| `FX.w2in` | 58,094 bytes | `313559d3272e84b5e6ecaee83cea8a3ef317e57ed1d7e0018a264e925de9b652` |

`SHA256SUMS.txt` に同じ値を記載している。

---

# W2In-Pads v1.0.1 (English)

A maintenance release of v1.0.0. It fixes drawing, input-lifecycle and storage
issues found by an independent code review and device use. There is no UI
redesign, no new feature and no input-model refactor. Package IDs
(`dev.w2in.vn` / `dev.w2in.fx`), signer (`dev.w2in.pads`), signing key and
saved-data formats are unchanged from v1.0.0.

## Fixes

### VN

- **VN-01 settings overflow**: `input[type="text"] { width: 100% }` overrode
  `.slot-text { width: calc(100% - 34px) }` by specificity. The selector is now
  `input.slot-text`, so the text field aligns with the dropdown on both edges.
  `select` also gets `min-width: 0` for the Flexbox minimum size.
- **VN-02 backlog cancel**: `pointercancel` / `lostpointercapture` no longer
  send a tap, flick or wheel; they only clear the operation state.
- **VN-03 pointer IDs**: the save/load hold, Auto, Forward and Backlog record
  the pointer that started the operation, so another finger's
  `pointerup` / `pointermove` / `pointercancel` cannot complete or clear it.
- **VN-04 lifecycle**: hiding, blur, page hide, mode changes, the settings
  screen, disconnect, permission revocation and the Runtime's
  `input.released` stop the hold, `requestAnimationFrame`, timers, pressed
  visuals, pointer capture and trackpad gestures. Input already released by
  the Runtime is not sent again.

### FX

- **FX-01 assignment margin**: `.dialog input[type="text"]` margin won over
  `.assign-row input`. It is now `.assign-row input[type="text"]`, and the
  input stays inside its row and the dialog at narrow sizes.
- **FX-02 input lifecycle**: pointer cancel / lost capture, hiding, blur,
  disconnect, permission revocation, Runtime `input.released` and edit-mode
  changes end drags, held click buttons, inertia and timers.
- **FX-03 resize**: a viewport/Canvas change during an operation cancels it
  instead of computing deltas across coordinate systems; a dragged component
  is restored.
- **FX-04 storage read failure**: a read failure is distinguished from "no
  saved data" and never overwrites existing data with defaults. VN does the
  same.

### Common

- **Save failures**: only a failed settings/preset save shows a toast.
  Successful saves are not made more verbose.
- **Extended scan codes**: model tests confirm that `ext` in existing JSON is
  preserved on import/export. The W2IN 1.0 SDK `extended` argument is not used
  by the packages; they rely on the SDK's E0 table. This is recorded as an open
  item, not a confirmed defect.

## W2IN reference

- Specification: W2IN 1.0 (`spec-v1.0` / `e1abd50`)
- Package format: 0.1 (manifest `specVersion: "0.1"`)
- Session protocol: 1 (manifest `protocol: {min: 1, max: 1}`)
- The manifest schema and SDK types in `spec/w2in-0.1/` were updated to W2IN 1.0.
- No specification, Runtime or custom SDK implementation was changed.

## Verification

- Python tests: 25 OK (official manifest schema, packaged licenses, signer
  continuity, deterministic build).
- Browser interaction tests: 34 passed / 0 failed, against the **mock SDK**,
  not a real W2IN Runtime. They cover settings-field geometry at several
  viewports (Japanese/English, light/dark), save/load hold, backlog
  tap/flick/cancel, multi-finger cases, trackpad gestures, FX inertia stop,
  resize cancel, drag restore, storage failures and JSON compatibility.
- Official W2IN `PackageReader` (W2IN 1.0 `e1abd50` `runtime-core`, built in a
  temporary copy): both packages load successfully; manifest, integrity,
  Ed25519 signature, signer ID, public-key fingerprint and SHA-256 match.
- Official manifest schema (W2IN 1.0): both packages validate.
- Signature: `keyId=dev.w2in.pads`, public-key SHA-256
  `e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d`
  (same as v0.2.3 / v1.0.0).
- Deterministic builds (identical input produces identical bytes).

## Unverified / open items

- Device display (LG WING / WSA), interaction with the IME open, SAF,
  clipboard, haptics and final injection into an RDP session.
- Import into W2IN Box, in-place update from v1.0.0, data carry-over and
  downgrade warnings.
- Execution on the W2IN 1.0 Runtime (only the official PackageReader and the
  mock SDK were used here).
- The internal `ext` is not passed explicitly to the SDK's `extended` argument.
- Full upstream parity is not claimed.

## Assets

| Asset | Size | SHA-256 |
| --- | --- | --- |
| `VN.w2in` | 60,017 bytes | `df86c0f16f79161a2238289afc542e24fb6004ce1c204c9207b52683c9e7e5ea` |
| `FX.w2in` | 58,094 bytes | `313559d3272e84b5e6ecaee83cea8a3ef317e57ed1d7e0018a264e925de9b652` |

`SHA256SUMS.txt` contains the same values.
