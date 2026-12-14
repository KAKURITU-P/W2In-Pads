# W2IN への仕様確認・拡張提案

Status: 提案。W2IN 本体のコードは変更していない。参照は
`v0.1.0-beta.7` / `f933ebd`。

VN/FX の移植は現行 0.1 の範囲で成立している。以下は必須の拡張ではなく、
他の Input 開発者にも有用な汎用改善案である。

## SQ-1 ポインタ移動量の単位を確定してほしい

- 現状: `docs/04-protocol.md` は legacy adapter が `dx*2` すると書くが、
  `LegacyTcpTransport.kt` は `dx` をそのまま送る。Display は
  `SENSITIVITY = 2` を掛ける。
- 影響: パッケージ側の倍率が 1.0 か 0.5 かでカーソル速度が 2 倍変わる。
- 提案: `pointer.move` の単位を仕様と SDK 型定義に明記し、adapter の
  実装と文書を一致させる。詳細と確認事項は
  [`pointer-scaling.md`](pointer-scaling.md)。

## SQ-2 キーの `extended` を明示できるようにしてほしい

- 現状: `key.down/up/tap(code)` に extended 引数が無く、SDK 内の表で推測される。
- 影響: JIS 配列・テンキー Enter・右側修飾キーなど、同じ Set-1 コードでも
  E0 の有無が変わる入力を表現できない。
- 提案: `key.down(code, { extended: true })` のような省略可能な引数。
  VN/FX は現状の表で足りているが、忠実性のためには明示できる方がよい。

## SQ-3 戻る操作をパッケージへ渡してほしい

- 現状: Android の戻るボタンに相当する API が無い。本家 VN は戻るで
  設定 → マウスモード → 終了の順に閉じる。
- 提案: Runtime が `back.requested` を送り、パッケージが
  `back.handled` を返す。未処理なら Runtime が既定の戻る動作を行う。
  UI を追加せずに本家の状態遷移を再現できる。

## SQ-4 描画領域とシステムバーの契約を明記してほしい

- 現状: `viewport.insetsCss` は渡されるが、WebView が edge-to-edge か
  既にインセット済みかが仕様からは分からない。
- 影響: パッケージがインセットを二重に適用する危険がある。
- 提案: 「パッケージの CSS viewport は何を含むか」を規範要件にし、
  パッケージがインセットを適用すべきかどうかを明記する。

## SQ-5 参照バージョンの固定方法

- W2In-Pads は `spec/w2in-0.1/` に参照時点の manifest schema と
  SDK 型定義を保存し、README にコミットを固定している。
- 仕様が破壊的変更をする場合は `protocolVersion` を上げ、
  `protocol.min/max` で交渉できる現行方針を維持してほしい。
