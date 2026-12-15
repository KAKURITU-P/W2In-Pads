# 検証用資産

VN/FX の画面キャプチャ、本家画像との比較、ブラウザ確認用のモック SDK を置く。
分析・残存差異は
[`../docs/vn-fx-faithful-port.md`](../docs/vn-fx-faithful-port.md) を参照。

| パス | 内容 |
| --- | --- |
| `captures/vn/` | VN の画面（402×662 CSS px） |
| `captures/fx/` | FX の画面（402×714 CSS px） |
| `captures/compare/` | 本家との並置・差分画像と `metrics.json` |
| `upstream/` | 本家 APK の既存キャプチャと UI XML（1080×1920） |
| `icons/` | 本家アイコン資産、合成スクリプト、外観比較（`docs/icon-migration.md`） |
| `official-reader/` | W2IN 公式 `PackageReader` で署名付きパッケージを読む JUnit ハーネス |
| `preview/w2in-sdk-mock.js` | ブラウザ確認用の SDK モック |
| `preview_server.py` | リポジトリを配信し `/__w2in/sdk.js` をモックに差し替えるサーバー |
| `captures/capture-vn.html`, `capture-fx.html` | 各画面を固定 CSS 寸法の iframe で描画するハーネス |
| `captures/capture_license.py` | CDP で VN / FX のライセンス画面を撮影（`websocket-client` と Chrome が必要） |
| `captures/crop_capture.py` | ハーネスのフルページ画像から各パネルを切り出す |
| `captures/compare_captures.py` | 本家画像との MAE・近接率・支配色と比較画像を生成 |

## 実行

```powershell
python verification/preview_server.py --port 8766
# http://localhost:8766/verification/captures/capture-vn.html
# http://localhost:8766/verification/captures/capture-fx.html
# http://localhost:8766/tests/interaction.test.html

python verification/captures/compare_captures.py verification/captures/compare-spec.json
```

キャプチャの再生成: ハーネスをブラウザで開き、フルページのスクリーンショットを
保存して `crop_capture.py` にパネル座標の JSON を渡す。比較画像の生成には
Pillow が必要。

## 注意

- 実機（LG WING）や本家 APK の実行環境は無い。
- 本家と比較できたのは保存済みの VN/FX メイン画面のみ。
- 本家画像は比較のために保持し、改変していない。
