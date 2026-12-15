# ポインタ移動量のスケール再評価

Status: 結論を `POINTER_LEGACY_SCALE = 1` に更新（0.2.1）。基盤側の仕様確認事項あり。

## 1. 問題

VN/FX の本家パッドは、指の移動量に `sensitivity`（`cursorSpeed`）を掛けた整数を
`{"t":"mouse","dx":...,"dy":...}` として Display へ送る。Display は
`MainActivity.kt` で `cursor += dx * SENSITIVITY`（`SENSITIVITY = 2`）する。

W2IN 版ではパッドが `pointer.move` を送り、Runtime が `InputEvent.PointerMove`
に変換し、legacy adapter が WingRDP の TCP プロトコルへ変換する。本家と
同じカーソル移動にするには、この経路全体の倍率を合わせる必要がある。

## 2. 参照コミット

| 役割 | リポジトリ / コミット | 根拠 |
| --- | --- | --- |
| 移植先 | W2IN `spec-v1.0` / `e1abd50`（W2IN 1.0。`pointer.move` の経路は beta.7〜beta.9 から同一） | `docs/04-protocol.md`, `runtime-core`, `transport-legacy` |
| ホスト | WingRDP `v1.4.2` / `f2656aa` | `main-client/.../MainActivity.kt`, `docs/INPUT_PROTOCOL.md` |
| 本家 VN | `V1.0.1-9-g968e1d9` | `MousePadView.emitMove` |
| 本家 FX | `V1.0.1` | `GridPadView.emitTpMove` |

## 3. 実測した経路

1. W2IN Runtime (`runtime-core/Session.kt`, `pointer.move`): `dx`, `dy` を
   範囲検査して `InputEvent.PointerMove(dx, dy)` を作る。ここでは倍率変更なし。
2. Legacy adapter (`transport-legacy/LegacyTcpTransport.kt`,
   `is InputEvent.PointerMove`): `{"t":"mouse","dx":event.dx,"dy":event.dy}`。
   **倍率変更なし。**
3. WingRDP Display (`MainActivity.kt`): `cursorX += dx * SENSITIVITY`
   （`SENSITIVITY = 2`）。
4. 本家パッド: `dx = (指の移動量 * sensitivity).toInt()` を送り、Display が
   さらに 2 倍する。

したがって、実際の beta.7〜beta.9 および W2IN 1.0 の経路で本家と一致するのは
**パッケージの dx = 本家パッドの dx（倍率 1.0）** である。

## 4. なぜ以前は 1/2 だったか

`docs/04-protocol.md` §4.8 には
`PointerMove(dx,dy) → {"t":"mouse","dx":dx*2,"dy":dy*2}` と書かれている。
0.2.0 はこの記述を根拠に、adapter が 2 倍するものとして 1/2 を送っていた。
しかし同じ文書が「legacy の正確な形は `LegacyTcpTransport.kt` を正とする」と
しており、固定コミットの実装は 2 倍していない。文書と実装が矛盾している。

| adapter の実際の挙動 | 本家に合わせる倍率 |
| --- | --- |
| `dx` をそのまま送る（beta.7〜beta.9 / W2IN 1.0 の実装） | **1.0**（採用） |
| 文書どおり `dx*2` を送る | 0.5 |

## 5. 実装

両パッケージに単一の定数を持つ。

```js
var POINTER_LEGACY_SCALE = 1;
```

本家の整数化（`trunc(dx * sensitivity)`）の後にこの倍率を掛け、
端数は持ち越す。倍率 1.0 では本家と同じ整数列になる。0.5 に変えれば
従来の 1/2 動作に戻せる。スクロール（`wheel`）は Display で倍化されないため
対象外である。

## 6. これは legacy transport 固有か

**はい。** 「Display が 2 倍する」は WingRDP の TCP 入力経路のホスト側挙動で、
W2IN のセッション仕様そのものではない。将来の transport やホストが同じ
倍率を持つ保証はない。パッケージが倍率を固定すると、そのホスト実装に
依存することになる。現状は固定バージョンの実環境に合わせるのが忠実性の
観点で正しいが、仕様としては単位を確定すべきである。

## 7. 基盤開発担当への確認事項

1. `pointer.move` の `dx/dy` は、legacy `mouse` イベントの値と同じ単位か。
   それとも 1/2 単位（adapter が 2 倍する）か。`docs/04-protocol.md` と
   `LegacyTcpTransport.kt` のどちらが規範か。
2. `dx*2` が正しい場合、beta.7〜beta.9 の adapter は仕様に対する実装漏れか。
   どのバージョンで修正される予定か。
3. `pointer.move` の単位を今後固定するか。固定するなら、
   legacy 以外の transport も同じ意味論に従うことを仕様に明記してほしい。
4. Display の `SENSITIVITY = 2` はホストの責務として残るか。
   パッドが `cursorSpeed` を掛けた上に Display がさらに 2 倍する現在の
   二重適用は意図された挙動か（本家パッドも同じ二重適用である）。
5. 端数の丸めはパッケージ側の持ち越しでよいか。ホストで再度丸める場合の
   推奨手順を共有してほしい。

詳細な拡張提案は [`spec-questions.md`](spec-questions.md) にもまとめている。
