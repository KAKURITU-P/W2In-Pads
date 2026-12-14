# 本家アプリアイコンの移植

Status: 画像資産を準備済み。Manifest の `icon` フィールドは、W2IN 基盤側の仕様確定まで**追加しない**。

## 1. 参照元

| アプリ | リポジトリ | 参照コミット | ライセンス |
| --- | --- | --- | --- |
| VN | `KAKURITU-P/WingRDPad-VN` | `V1.0.1-9-g968e1d9` / `968e1d93f86d9c2d5ed87f0c5b4ce89f8610caf6` | Apache-2.0 |
| FX | `KAKURITU-P/WingRDPad-FX` | `V1.0.1` / `4bc5e1a3995fdd71cb464af57825a8e0a2b3323b` | Apache-2.0 |

Copyright 2026 かくりつ（確率P）。本家ソースリソースを使用し、APK からの
抽出は行っていない。

使用したファイル（リポジトリ内のパス）:

- VN: `src/main/res/mipmap-xxxhdpi/ic_launcher_foreground.png`,
  `src/main/res/mipmap-xxxhdpi/ic_launcher.png`,
  `src/main/res/mipmap-anydpi-v26/ic_launcher.xml`,
  `src/main/res/values/colors.xml`
- FX: `app/src/main/res/mipmap-xxxhdpi/ic_launcher_foreground.png`,
  `app/src/main/res/mipmap-xxxhdpi/ic_launcher.png`,
  `app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml`,
  `app/src/main/res/values/colors.xml`

参照ファイルは `verification/icons/upstream/{vn,fx}/` に保存している。

## 2. 合成方法

両アプリの adaptive icon は、単色の背景 `#00E5FF`
（`@color/ic_launcher_background`）と 108 dp の前景ビットマップで構成される。
W2IN 用は 256×256 の正方形なので、前景 432×432（xxxhdpi）を
256×256 に縮小し、同色の背景へ alpha 合成した。再デザインや AI による
再生成は行っていない。Android のマスク（円・角丸）は適用せず、
adaptive icon の全面をそのまま正方形に収めている。

再生成:

```powershell
python verification/icons/make_icons.py
```

## 3. 成果物

| パッケージ | 配置 | 解像度 | サイズ | SHA-256 |
| --- | --- | --- | --- | --- |
| VN | `packages/vn/assets/icon.png` | 256×256 PNG (RGB) | 19,460 bytes | `b456b7cc53e2c1113c9fd21cff08baa5924e59ef9e17953666017426c20c92e5` |
| FX | `packages/fx/assets/icon.png` | 256×256 PNG (RGB) | 19,086 bytes | `d84190a355bda162e384883262d366c772b2c9a981556f9b9cd8dc239d1d7c04` |

上限 512 KiB に対して十分小さい。

## 4. 本家との外観比較

`verification/icons/icon-comparison.png` に、各アプリの
「本家 legacy `ic_launcher.png`（256 に拡大）」「adaptive 合成」
「差分 ×3」を並べた。

- 中央のマークと配色は本家のまま。
- legacy アイコンは前景がやや大きく見えるが、adaptive icon の
  前景は 72 dp の表示領域を前提にしているため、合成結果の方が
  Android 8 以降の実際のランチャー表示に近い。
- 差分は主にスケーリングとマスクの有無による。256×256 での平均絶対誤差は
  VN 16.64、FX 15.90（0–255）。中央画素は両方とも `(106,106,106)` で一致する。

## 5. パッケージへの組み込み

- `assets/icon.png` を VN/FX の両パッケージに含めた。パッケージビルダーは
  content 以外の安全な相対パスも取り込むため、`manifest.entry`
  （`content/index.html`）とは別の `assets/` に置ける。
- ビルド時に `integrity.files` が再生成され、`assets/icon.png` の
  SHA-256 も含まれる（`tools/inspect_w2in.py` で確認）。
- Manifest の `"icon"` フィールドは**まだ追加していない**。W2IN の
  `docs/19-specification-maturation.md` §19.3 はこれを
  「Proposed; not implemented」としており、確定仕様ではないため。
  現行 Runtime（`v0.1.0-beta.7`）は未知の manifest フィールドを無視するが、
  仕様確定前に正式フィールドとして扱わない方針に従う。
- バージョンは未リリースの 0.2.2。公開済み v0.2.1 の Release 成果物は
  変更していない。

## 6. 互換性

- 画面・機能・操作・プリセット・保存データの形式は変更していない。
- パッケージ ID（`dev.w2in.vn`, `dev.w2in.fx`）、publisher、
  ポインタ倍率（1.0）、署名方針は変更していない。
- 追加ファイルは Runtime から参照されないため、既存 Runtime の動作に
  影響しない。`assets/icon.png` は将来のアイコン対応 Runtime が
  manifest で参照できるよう同梱しておく。
- 現行 Runtime での読み込みは `tools/inspect_w2in.py` と、
  W2IN `v0.1.0-beta.7` の `PackageReader` で確認する（移管時の確認方法）。
- 仕様確定後に行うこと: manifest へ `"icon": "assets/icon.png"` を追加し、
  ビルダーの検証（PNG/JPEG、256 推奨、最大 1024、512 KiB、安全なパス、
  integrity 対象）とテストを更新し、再ビルドする。
