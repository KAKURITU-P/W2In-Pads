# W2In-Pads v0.2.2

> v0.2.2 として公開済み（2026-12-14）。この文書は公開前の下書き時点の記録である。
> 実際の Release Notes は GitHub の v0.2.2 を参照。

## 日本語

W2In-Pads v0.2.2 は、VN / FX パッケージに本家 Android アプリのアイコンを
追加する更新です。W2IN Box v0.1.0-beta.8 で導入された任意の manifest
`icon` フィールドに対応します。

- 本家 WingRDPad-VN / WingRDPad-FX の adaptive icon（背景 `#00E5FF` +
  前景）を 256×256 PNG に合成して同梱。再デザインはしていません。
- `"icon": "assets/icon.png"` を VN/FX の manifest に指定。
- アイコン表示には **W2IN Box beta.8 以降**が必要です。beta.7 でも
  パッケージは実行できますが、アイコンは表示されません。
- 画面・操作・プリセット・保存データ・権限・ポインタ倍率の変更はありません。
- VN/FX は **未署名の評価用ビルド**です。既存の公式署名鍵は利用できず、
  新しい鍵で公式パッケージの署名を代替するものでもありません。取り込みには
  Runtime の明示的な承認が必要で、既存の署名済み VN/FX を直接更新できない
  場合があります。
- 物理端末でのアイコン表示と承認 UI はまだ確認されていません。
- 比較画像・出典・ハッシュは `docs/icon-migration.md` を参照。

## English

W2In-Pads v0.2.2 adds the original Android application icons to the VN and FX
packages and uses the optional manifest `icon` field introduced with W2IN Box
v0.1.0-beta.8.

- The upstream adaptive icons (background `#00E5FF` plus foreground) are
  composed into 256×256 PNGs. No redesign.
- `"icon": "assets/icon.png"` is declared by both packages.
- **W2IN Box beta.8 or later** is required to display the icon. The packages
  still load on beta.7, but no icon is shown.
- No changes to the UI, controls, presets, saved data, permissions or pointer
  scaling.
- VN/FX are **unsigned evaluation builds**. The official signing key is not
  available, and this does not replace the official signatures with a new key.
  Import requires explicit runtime approval, and an existing signed VN/FX
  installation may not be directly updatable.
- Icon display and the consent UI have not yet been verified on a physical
  device.
- See `docs/icon-migration.md` for sources, comparison image and hashes.
