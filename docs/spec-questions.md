# W2IN への仕様確認・拡張提案

Status: 提案。W2IN 本体のコードは変更していない。参照は
`spec-v1.0` / `e1abd50`（W2IN 1.0、`spec/w2in-0.1/` の固定コピー）。
SQ-1 のポインタ経路の確認は `v0.1.0-beta.7` / `f933ebd` で行い、
beta.8 / beta.9 / W2IN 1.0 でも実装は同一である。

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

- 現状: W2IN 1.0 の SDK（型定義・実装）では `key.down/up/tap(code, extended?)`
  が利用できる。パッケージ側は extended を明示せず、SDK 内の表による推測を
  使っている（JIS 配列・テンキー Enter・右側修飾キーなど、同じ Set-1
  コードでも E0 の有無が変わる入力は依然として区別しにくい）。
- 影響: 拡張キーの表現が SDK の推測表に依存する。
- 提案: 推測表の根拠を仕様に明記し、必要な場面で extended を明示できる
  経路を維持する。VN/FX は現状の表で足りている。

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
