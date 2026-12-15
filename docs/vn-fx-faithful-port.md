# VN / FX 忠実移植（0.2.1）と検証記録

> **1.0.0 の追記**: ライセンス表示を VN / FX で整理・統一し、`LICENSE`、
> `NOTICE`、`THIRD_PARTY_NOTICES.md` を各パッケージに同梱した。帰属の分類は
> [`attribution.md`](attribution.md)、リリース内容は
> [`release-notes-v1.0.0.md`](release-notes-v1.0.0.md)。

> **0.2.3 の追記**: VN/FX を公式配布鍵 `dev.w2in.pads` で署名した（Pre-release）。
> 詳細は [`../SIGNING.md`](../SIGNING.md) と
> [`versioning.md`](versioning.md)。

> **0.2.2 の追記**: 本家アイコンを `assets/icon.png` として追加し、manifest の
> `icon` に指定した（W2IN beta.8 対応）。詳細は
> [`icon-migration.md`](icon-migration.md)。以下の本文は 0.2.1 時点の記録である。

Status: Beta。この文書は W2IN 0.1 の上で WingRDPad-VN / WingRDPad-FX を
忠実に再現するための、要件抽出・実装・比較・残存差異の記録である。

> 完全互換は確認していない。ここに書かれた以上のことは主張しない。
> 旧 0.1.0 版の説明は W2IN リポジトリの `docs/02`, `docs/12`, `docs/15` にあり、
> 本版の内容はこの文書を正とする。

このリポジトリは W2IN から独立した VN/FX 開発用である。移管元は
W2IN `feature/vn-fx-faithful-port` のコミット `402ecc2`（2026-12-14）。
W2IN 本体は外部の公開規格・実行環境として参照する。

## 17.1 参照元と来歴

2026-12-14 時点で取得したリポジトリ。

| プロジェクト | リポジトリ | バージョン / コミット |
| --- | --- | --- |
| 移植元 VN | `KAKURITU-P/WingRDPad-VN` | `V1.0.1-9-g968e1d9` / `968e1d93f86d9c2d5ed87f0c5b4ce89f8610caf6`（2026-12-08） |
| 移植元 FX | `KAKURITU-P/WingRDPad-FX` | `V1.0.1` / `4bc5e1a3995fdd71cb464af57825a8e0a2b3323b`（2026-12-09） |
| 実行環境参照 | `KAKURITU-P/W2In` | `v0.1.0-beta.7` / `f933ebd39fa0cfd1e06c7cb9bc565d59e8136a6e`（当時の記録。`spec/w2in-0.1/` の現在の固定コピーは W2IN 1.0 / `spec-v1.0` / `e1abd50`） |
| 移植先（このリポジトリ） | `KAKURITU-P/W2In-Pads` | `0.2.1`（W2IN から独立） |
| Display 参照 | WingRDP ワークスペース | `v1.4.2` / `f2656aa`（入力プロトコルと `SENSITIVITY = 2`） |

VN はタグ `V1.0.1` の 9 コミット後、FX はタグ `V1.0.1` そのものである。
Android パッケージ ID は VN が `com.kakuritu.wingrdpad.vn`、FX が
`com.kakuritu.wingrdpad.vol2`。W2IN 側のパッケージ ID
`dev.w2in.vn` / `dev.w2in.fx` は既存の公式版から変更していない。

## 17.2 本家ソースから抽出した要件

既存の移植報告は参照せず、上記コミットのソースを直接読んで要件にした。
以下は代表的な値だけを挙げる。

### 17.2.1 VN

- 画面は 1 列の縦構成。ステータスバー、プリセットバー 34 dp、コンテンツ。
  ステータスバーとコンテンツはプリセットバーを除いた残りを 0.14 / 0.86 で
  分ける（`MainActivity.buildStatusBar` / `buildContentArea`）。
- ステータスバー: 接続ドット 32 dp + 設定/セーブ/ロード/マウスの 4 ボタン。
  ボタンは横 margin 3 dp、縦 margin 4 dp。
- VN 面: 左列 0.38（ESC 0.5、オート 0.5、バックログ 1.0）、送り 0.62。
  左右の重みは送りの margin を除いた幅に対して配分される。
- セーブ/ロードは **550 ms** の長押しで確定。`ValueAnimator` は線形、
  指を離す/キャンセルで破棄、発火後は指を離すまで再発火しない。
  進捗 42% を超えるとラベルが白になる。
- バックログ: タップで割当送信。スワイプは 34 dp ごとにホイール ±120。
  フリックモードでは 36 dp 以上・1000 ms 以内の上下フリックで
  PageUp / PageDown。タップ判定は 18 dp・500 ms。
- トラックパッド (`MousePadView`): 24 px（生ピクセル）/ 280 ms のタップ、
  420 ms 長押しで左ボタン保持、2 本指スクロール、2 本指タップで右クリック、
  下部 54 dp の左右ボタン、ボタン保持中のもう一方の指でのドラッグ。
  sensitivity 既定 1.5、scrollFactor 既定 1.5、自然スクロール対応。
- キー送信順は「修飾キー down → 通常キー down/up（またはマウス操作）→
  修飾キー up の逆順」。Backlog のフリック用 PageUp/PageDown は
  タップ送信から除外する。
- 5 アクション × 3 スロット。JSON は
  `{app:"WingRDPad-VN", version:2, activePreset, presets}`、
  旧形式はフラットな割り当て JSON。プリセットは自動保存。
- 新規インストールの既定プリセットは「サノバウィッチ」内容
  （S / L / A / R / Enter）。「初期化」は `KeyEntry.defaultFor`
  （E / ホイール上 / A / F5 / F7）に戻す。この 2 つは別物である。
- 日本語/英語、明/暗テーマ、Display からの `cursorSpeed` /
  `scrollSpeed` / `naturalScroll`。

### 17.2.2 FX

- 20 列 × 24 行。上 2 行はシステム領域。`cellW = width/20`,
  `cellH = height/24` で、グリッドは描画領域全体を占める。
- システム行: 接続ランプ（0〜1 列）、プリセット（1〜9）、編集（9〜12）、
  追加/削除（12〜15）、設定（15〜20）。セパレータは通常 1/9/15、
  編集時 1/9/12/15。
- 部品はキー、トラックパッド、トラックパッド＋スクロール。
  パレットは 17 種（トラックパッド 16×12、トラックパッド＋スクロール
  20×12、キーは幅 2/4/8/10/20 × 高さ 2/4/6）。
- 追加: パレットから左または横 24 dp 以上ドラッグ → ゴースト。
  離したセルの中央に配置し、重なる場合はマンハッタン距離で最近傍の
  空きセルへスナップ。空きが無ければ追加しない。
- 移動: 編集モードでドラッグ、セル単位で live snap。離した位置が
  不正なら最近傍、無ければ元に戻す。「追加」ボタン上で離すと削除。
- 1 部品あたり最大 3 エントリ。修飾キーは down → 通常 → up。
- トラックパッド: 24 px（生ピクセル）/ 250 ms タップ、420 ms 長押し、
  2 本指タップで右クリック、2 本指スクロール、右端 20% のスクロール帯、
  下部 1/6 の左右クリック、慣性スクロール（`exp(-4t)`、速度 80 未満で停止）。
- 保存 JSON: backup（全プリセット）、selected（選択中）、shared
  （name + preset）。旧 `layouts` 形式と旧システムラベルも読む。
  不正な JSON は現在の状態を変更しない。
- 色は Canvas に固定された明色パレットで、暗色テーマは存在しない。

## 17.3 実装

### 17.3.1 構成

| ファイル | 役割 |
| --- | --- |
| `packages/vn/content/vn-model.js` | DOM 非依存。キーカタログ、エントリ、プリセット、JSON 入出力 |
| `packages/vn/content/app.js` | VN 面、設定画面、長押し、バックログ、トラックパッド、永続化 |
| `packages/vn/content/style.css` | 本家の色・寸法・明暗テーマ |
| `packages/fx/content/fx-model.js` | DOM 非依存。20×24 モデル、配置、重なり、スナップ、JSON |
| `packages/fx/content/app.js` | Canvas 描画、タッチ状態機械、編集、トラックパッド、ダイアログ |
| `packages/fx/content/style.css` | ダイアログのみ（グリッドは Canvas） |

VN は本家が View ベースなので DOM/CSS で構造と寸法を再現し、
ボタン内部の描画（長押し進捗、バックログ、トラックパッド）は
CSS/JS で本家の描画式に合わせた。FX は本家が Canvas なので
1 枚の Canvas に同じ座標系で描画する。

### 17.3.2 権限

両パッケージとも required 8 個、optional なし。

`input.keyboard`, `input.pointer`, `input.scroll`, `storage.private`,
`display.info`, `storage.document`, `feedback.haptic`, `clipboard.write`

- `input.text` は要求しない。本家は Unicode テキスト API を使わず、
  A-Z/0-9 を Set-1 スキャンコードに変換して送るだけだからである。
- `input.display-touch` は要求しない。VN/FX に切替 UI が無いからである。
  VN の hello は本家同様 displayTouch=true で、legacy adapter が接続時に
  有効にする。
- `session.disconnect` は要求しない。本家に切断 UI が無い。
- 任意ファイルアクセス、外部通信、Android API、Runtime 内部 API は使わない。

### 17.3.3 ポインタ単位

WingRDP Display は `mouse` イベントの dx/dy に `SENSITIVITY = 2` を掛ける
（`MainActivity.kt`）。W2IN beta.7 の LegacyTcpTransport は
`pointer.move` の dx/dy を変更せず `mouse` へ渡す
（`LegacyTcpTransport.kt` の `InputEvent.PointerMove`）。したがって
W2IN パッケージは本家パッドが送る値と同じ dx/dy を送ればよい。

`docs/04-protocol.md` は adapter が 2 倍すると記述しているが、固定した
コミットの実装と一致しない。0.2.0 はこの記述に従って 1/2 を送っていたため、
0.2.1 で修正した。経緯と基盤側への確認事項は
[`pointer-scaling.md`](pointer-scaling.md) を参照。

実装は本家の `(dx * sensitivity).toInt()` を計算し、単一の定数
`POINTER_LEGACY_SCALE`（現在 1）を掛けて端数を持ち越す。adapter が将来
文書どおり 2 倍した場合は 0.5 に変更できる。スクロールは Display で
倍化されないため、そのまま送る。

### 17.3.4 イベントのバッチング

Android の `MotionEvent` は 1 フレーム分の全ポインタ位置をまとめて届ける。
Pointer Events は指ごとに届くため、`requestAnimationFrame` で 1 回に
まとめてから本家の状態機械へ渡す。これにより 2 本指スクロールが
`22 + 23` ではなく `45` の 1 イベントになる（17.6 で確認）。

## 17.4 互換性マトリクス

凡例: **C** ソース一致 + 自動テスト、**V** 本家画像と比較、
**F** 忠実だが環境上未確認、**A** Android/ホスト固有で代替、
**P** 部分実装、**N** 未実装、**D** 規格拡張が必要。

### 17.4.1 VN

| 機能 | 本家の根拠 | 状態 | 根拠・差 |
| --- | --- | --- | --- |
| メイン配置（0.14 / 34 dp / 0.86、38:62、0.5:0.5:1） | `MainActivity` | C, V | XML の bounds と 1 px 未満で一致 |
| ステータスバー（ドット + 4 ボタン） | `MainActivity`, `ConnectionDot` | C | 接続テスト、DOM 計測 |
| セーブ/ロード 550 ms 長押し | `HoldProgressButton` | C | 短押し無送信、650 ms で送信を自動確認 |
| 進捗表示・キャンセル・再発火なし | 同上 | C | 同上 |
| ESC（0x01 即時） | `MainActivity.sendEsc` | C | 実装。ボタンは割当非依存 |
| 5 アクション × 3 スロット | `KeyMapping`, `SettingsScreen` | C | モデルテスト |
| 修飾キーの送信順 | `sendKeySequence` | C | モデルテスト |
| バックログのタップ/ホイール/フリック | `BacklogButton` | C | ブラウザテスト（R、PageUp） |
| トラックパッド（移動/タップ/長押し/2 本指/右タップ/ボタン） | `MousePadView` | C, F | 代表ジェスチャを自動確認。端の遷移は F |
| プリセット新規/改名/削除/切替 | `MainActivity` | C | ブラウザテスト、モデルテスト |
| 既定プリセット（サノバウィッチ内容） | `loadPresets`, `applyDistributionDefault` | C | モデルテスト |
| VN JSON（version 2）と旧フラット形式 | `exportSettingsJson`, `importSettingsJson` | C | モデルテスト、ブラウザで入出力 |
| 既存 W2IN 保存データの移行 | 旧 `vn.settings` | C | ブラウザテスト |
| ファイル入出力・クリップボード | SAF / Clipboard | F | ホスト API をモックで確認。実機の SAF は未確認 |
| 日本語/英語 | `LocaleHelper` | C | 両言語の画像 |
| 明/暗テーマ | `values`, `values-night` | C, V | 暗色は本家画像と比較 |
| 設定画面の構成 | `SettingsScreen` | F | 構成・操作は一致。見た目は DOM 近似 |
| Android の戻る（設定 → マウス → 終了） | `onBackPressed` | D | W2IN は戻るイベントを公開していない |
| トースト / AlertDialog | Android widgets | A | DOM ダイアログとトーストで代替 |
| 触覚 | `performHapticFeedback` | A | W2IN の抽象効果のみ |

### 17.4.2 FX

| 機能 | 本家の根拠 | 状態 | 根拠・差 |
| --- | --- | --- | --- |
| 20×24 グリッド、上 2 行 | `GridPadView` | C, V | 本家画像と 98.7% 近接 |
| システム行の区画・セパレータ | 同上 | C | 画像比較 |
| 部品 3 種、パレット 17 種 | 同上 | C | モデルテスト |
| 部品追加（ドラッグ/ゴースト/スナップ） | 同上 | C | ブラウザテスト |
| 部品移動・live snap・削除 | 同上 | C | ブラウザテスト |
| 重なり・境界判定 | `isValid`, `componentBoundsValid` | C | モデルテスト |
| キー割り当て（3 スロット） | `showAssignDialog` | C | ブラウザテスト（Z 送信） |
| プリセット管理 | `showPresetEditDialog` | C | ブラウザテスト |
| backup / selected / shared JSON | `exportBackupJson` ほか | C | モデルテスト、ブラウザテスト |
| 旧 `layouts`・旧ラベル | `importSettingsJson` | C | モデルテスト |
| 既存 W2IN 保存データの移行 | 旧 `fx.state` | C | ブラウザテスト |
| トラックパッド + スクロール帯 | `GridPadView` | C, F | 移動/スクロール帯を自動確認。端の遷移は F |
| 慣性スクロール | `flingRunnable` | C | 減衰イベント列を確認 |
| システムキー一覧 | `MainActivity.systemKeys` | C | モデルテスト |
| 既定配置と ESC の解釈 | `defaultComponents`, `initialEntries` | C | ESC が E+S+C になる本家挙動も再現 |
| 常時明色テーマ | Canvas 固定色 | C | 本家通り暗色なし |
| 触覚 | `performHapticFeedback` | A | 抽象効果のみ |
| AlertDialog / Toast | Android widgets | A | DOM で代替 |
| Android immersive mode | `MainActivity` | A | ホストが描画領域を管理 |

## 17.5 入力イベント比較

本家は `{"t":...}` の行 JSON を TCP で送り、W2IN 版は SDK の
メッセージを送る。legacy adapter が後者を前者へ変換する。

| 操作 | 本家が送るもの | W2IN 版が送るもの | 結果 |
| --- | --- | --- | --- |
| A キー | `{"t":"key","sc":30,"down":true,...}` → up | `key.down {code:30}` → `key.up` | 一致 |
| セーブ 550 ms | 割当（既定 S）down/up | `key.down {code:31}` / up | 一致（自動確認） |
| Shift + A | Shift down → A down/up → Shift up | 同じ | 一致（モデル） |
| 1 本指 50 px（sens 1.5） | `mouse dx=75` → Display で 150 px | `pointer.move dx=75` → adapter 75 → Display 150 px | 一致 |
| 2 本指 30 px スクロール | `scroll dy=45` | `wheel dy=45` | 一致（自動確認） |
| 1 本指タップ | `tap btn=left` | `pointer.click left` | 一致 |
| 長押し 420 ms | `btn left down` → up | `pointer.button left down` → up | 一致（自動確認） |
| 2 本指タップ | `tap btn=right` | `pointer.click right` | 一致（自動確認） |
| バックログ上フリック | `key sc=0x49 down/up e=1` | `key.down/up {code:73}`（SDK が extended） | 一致（自動確認） |
| FX ESC 部品 | E, S, C の順に down/up | `key.down/up 18, 31, 46` | 一致（本家の癖も再現） |
| FX スクロール帯 20 px | `scroll dy=30` | `wheel dy=30` | 一致（自動確認） |

確認方法: `tests/interaction.test.html` がモック SDK のイベント列を検査する。
19 テストすべて成功（`tests/results.json`）。

## 17.6 外観比較

### 17.6.1 比較条件

本家の既存キャプチャは Sony G8341、1080×1920、UI XML 付きである。
XML の固定 dp 寸法（32 dp の接続ドット = 86 px、プリセットボタンの
margin 5 dp = 13 px など）から密度 2.6875（430 dpi）と判断した。

- VN: 本家はシステムバーを含むため、アプリ領域 `[0,75]-[1080,1855]` を
  切り出して 402×662 CSS px に縮小。本家キャプチャは暗色テーマ。
- FX: immersive で全画面。1080×1920 を 402×714 CSS px に縮小。
- 移植版は同じ CSS 寸法の iframe で描画し、`devicePixelRatio=1`。

本家 APK の実機・エミュレータがこの環境に無いため、これらは
リポジトリに保存されていた既存キャプチャを使用した。残りの画面の
本家画像は取得できず、偽造もしていない。

### 17.6.2 構造の比較（VN、UI XML の bounds から）

| 要素 | 本家 px | 本家 dp（/2.6875） | W2IN 版 CSS px |
| --- | --- | --- | --- |
| ステータスバー高 | 236 | 87.81 | 87.91 |
| プリセットバー高 | 91 | 33.86 | 34.00 |
| コンテンツ高 | 1453 | 540.65 | 540.09 |
| 左列幅 | 402 | 149.58 | 149.72 |
| 送り幅 | 657 | 244.47 | 244.28 |
| ESC 高 | 350 | 130.23 | 130.02 |
| オート高 | 350 | 130.23 | 130.02 |
| バックログ高 | 701 | 260.84 | 260.05 |

### 17.6.3 ピクセル比較

`verification/captures/compare/` に並置画像と差分画像、
`metrics.json` に数値を保存した。MAE は 0–255 の平均絶対誤差、
近接率はチャンネル差 32 以下の画素の割合。

| 比較 | MAE | 近接率 | 支配色（本家 → 移植版） |
| --- | --- | --- | --- |
| VN メイン（暗色） | 5.17 | 95.5% | `#2E3440` 74.1% → 86.0% |
| VN メイン（明色、参考） | 197.67 | 0.6% | 本家が暗色のため不一致。これは隠さない |
| FX メイン | 2.11 | 98.7% | `#FFFFFF` 37.1→37.8%、`#E3E9F0` 36.5→35.1% |

支配色だけでなく、近接率と構造寸法で確認している。フォント、
アンチエイリアス、Android のボタン描画が異なるため、残差はゼロではない。

### 17.6.4 取得した画面

- VN: メイン（日/英、明/暗）、マウスモード、設定（日/英）、
  プリセット選択、JSON エクスポート
- FX: メイン（日/英）、編集モード、パレット、キー割り当て、
  プリセット編集

## 17.7 データ互換性と移行

### 17.7.1 VN

- 本家の入出力 JSON をそのまま扱う:
  `{app:"WingRDPad-VN", version:2, activePreset, presets:{name:{action:{entries}}}}`。
  entry は `{text}` か `{sc, ext, mouse}`。
- 旧フラット JSON は現在のプリセットへ適用。
- `presets` を持つ文書は、既知のアクションが 1 つも無いプリセットが
  あれば文書全体を拒否（本家と同じ）。
- 未知のアクションは無視し、不足アクションは既定値で補う（本家と同じ）。
- W2IN 保存キー: `key_presets`, `active_preset`, `key_mappings`
  （本家 SharedPreferences と同じ名前）。旧 W2IN 版の `vn.settings`
  （`{presets, activePreset}`）を初回に読み、新キーへ移行する。
- 本家の「配布時既定の差し替え」は新規インストールにだけ適用する。
  既存 W2IN 利用者のプリセットは上書きしない（データ保全を優先）。

### 17.7.2 FX

- 本家の backup / selected / shared JSON をそのまま扱う。
  backup は旧 `layouts` 形式も受け付ける。
- `app` が存在して `WingRDPad-FX` でなければ拒否。不正な部品、
  範囲外、重なりは文書全体を拒否し、現在の状態を変更しない。
- 旧システムラベル（日本語を含む）を正規化。
- W2IN 保存キー: `fx.state`（`{presets, activePreset}`）。
  旧 W2IN 版と同じ形式なので、ダウングレードしてもプリセットは読める。

### 17.7.3 署名

公式の秘密鍵はこのリポジトリに含まれない。パッケージ ID
（`dev.w2in.vn` / `dev.w2in.fx`）と publisher 情報は既存の公式版から
変更していない。既存配布物の署名鍵 ID `dev.w2in.reference` の公開鍵だけを
`signing/dev.w2in.reference.public` に記録し、秘密鍵は置いていない。

署名鍵を偽装せず、`dist/VN.w2in` と `dist/FX.w2in` は
**未署名の検証用パッケージ** としてビルドした。署名済みリリースは
鍵の保持者が W2IN のリリース手順で作成する。未署名パッケージは
Runtime の明示的なユーザー承認が必要である。詳細は
[`../SIGNING.md`](../SIGNING.md)。

## 17.8 再現手順

```powershell
# パッケージ（Python 3 標準ライブラリのみ）
python tools/build_w2in.py packages/vn dist/VN.w2in
python tools/build_w2in.py packages/fx dist/FX.w2in
python tools/inspect_w2in.py dist/VN.w2in
python tools/inspect_w2in.py dist/FX.w2in

# モデルテスト（Node 不要、js2py）とビルダーテスト
python tools/run_js_tests.py tests/vn_model.test.js tests/fx_model.test.js
python -m unittest discover -s tests -p "test_*.py"
python tools/check_i18n.py

# プレビュー（別ターミナル）
python verification/preview_server.py --port 8766
# http://localhost:8766/tests/interaction.test.html
# http://localhost:8766/verification/captures/capture-vn.html
# http://localhost:8766/verification/captures/capture-fx.html
```

ビルダーの出力は W2IN `v0.1.0-beta.7` の公式 `PackageReader` でも読み込みを
確認済み（manifest ハッシュも一致）。その後 beta.8 / beta.9 でも検証した
（[`../CHANGELOG.md`](../CHANGELOG.md)）。W2IN 本体はこのリポジトリに含めず、
外部の公開規格・実行環境として参照する。

## 17.9 残存差異

1. 本家画像と比較できたのは VN/FX のメイン画面だけ。マウス、設定、
   ダイアログ、編集画面は本家画像が無い。
2. Android の AlertDialog / Toast / Spinner と DOM の見た目は同一でない。
3. フォントとテキスト描画が異なる（同梱フォント無し）。
4. 触覚の強さ・波形は端末依存で、抽象効果しか使えない。
5. Chrome の Pointer Events と Android `MotionEvent` の端条件
   （キャンセル、ポインタ順序、3 本指以上）は完全には一致しない。
   フレーム単位のバッチングで主要な差を吸収している。
6. SDK は拡張スキャンコードをコード表から推測するため、
   パッケージ側から `extended` を明示できない。
7. ハードウェアの戻る操作は W2IN 0.1 に公開 API が無い。
8. SAF のファイル選択、クリップボード、共有、触覚はモックで確認したのみで、
   実機の LG WING では確認していない。
9. RDP セッションへの最終注入は確認していない。確認できたのは
   Display が受け取る入力までである。
10. システムバーのインセットの扱いはホスト依存。パッケージは描画領域全体を
    使う。
11. テーマは Display の `display.config.theme` を優先する。本家は端末の
    暗色設定に従うため、この対応付けは移植上の判断である。
12. VN の旧 W2IN データ移行後は、本家の配布既定差し替えを適用しない
    （利用者データ保全のため）。
13. ポインタ倍率はホストの legacy transport 実装に依存する。固定した
    W2IN beta.7 + WingRDP 1.4.2 では 1.0 で一致するが、基盤側の仕様確定が
    必要（SQ-1）。

## 17.10 W2IN 規格への提案

現行 0.1 の範囲で移植は成立しており、**必須の拡張は無い**。
提案の正本は [`spec-questions.md`](spec-questions.md) に置く。

- **SQ-1 ポインタ移動量の単位**を確定する（[`pointer-scaling.md`](pointer-scaling.md)）。
- **SQ-2 キーの `extended` 明示**: `key.down/up/tap(code, {extended})`。
- **SQ-3 戻る操作の標準化**: `back.requested` / `back.handled`。
- **SQ-4 描画領域とシステムバーの契約**: `viewport.insetsCss` の扱い。
- **SQ-5 参照バージョンの固定**: `protocol.min/max` による交渉の維持。

## 17.11 成果物

- `dist/VN.w2in`（`dev.w2in.vn` 0.2.1、未署名の検証用）
- `dist/FX.w2in`（`dev.w2in.fx` 0.2.1、未署名の検証用）
- `packages/vn/`, `packages/fx/`（ソース）
- `verification/captures/vn/`, `fx/`, `compare/`（画面・比較画像と metrics）
- `verification/upstream/`（本家キャプチャと UI XML）
- `tests/`（モデルテスト、ブラウザ操作テスト、ビルダーテスト、結果）
- `docs/`（この文書、ポインタ倍率、仕様確認事項）
