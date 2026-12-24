# Perception Conjectures

AI による知覚法則の自律的発見。[Claude Conjectures](https://www.anthropic.com/conjectures) を参考に、
視覚についての「新しく、重要で、反証できる予想」を集めるプロジェクトです。

**ここにあるのは検証を待つ予想で、発見ではありません。人間を対象にした実験はまだ一つも行っていません。**
「新しい」は「調べた範囲で見つからなかった」という意味です。検索した言葉は各ページに残しています。

目標は100個。ただし品質重視で、数のために条件をゆるめません。

## 採用した予想(3)
| 番号 | 予想 | 証拠の段階 | 重要度 | 実験設計 |
|---|---|---|---|---|
| [PC-001](conjectures/PC-001.md) | 一瞬だけ見せると、錯視どうしの個人差がそろう | C | 4 | あり |
| [PC-002](conjectures/PC-002.md) | A=B、B=C でも、C=A とは見えない | C | 4 | あり |
| [PC-003](conjectures/PC-003.md) | 文脈錯視の作用と反作用:二つの歪みの比は精度の逆比 | C | 4 | あり |

証拠の段階: A = このプロジェクトの解析が支持 / B = 既存の実験結果から導かれる / C = 理論からの推測

## 保留(1)
- **C0019** 周辺で測った錯視の個人差の半分以上は、同じ人の中の「場所の差」である: 批判AIは採用としたが「迷った末」とも書いた。「迷う候補は採用しない」の決まりに従い、メインが保留にした。守れる新しさは、分散の比と、同じ場所での錯視どうしの一致。

## そのほかの候補
不採用 20、取り下げ 9。理由は `candidates/reviews/` と各候補の `revision_note_ja` にあります。

## 中身
- `docs/protocol.md` 進め方と採用の条件 ・ `docs/theory_map.md` 既存理論 ・ `docs/open_puzzles.md` 未解決の謎 ・ `docs/findings.md` 確かめたこと
- `candidates/` 候補、審査、設計 ・ `tools/` 刺激、モデル、検出力の道具 ・ `analysis/` 解析
- 錯視画像のもと: [illusion-image-index](https://github.com/eijwat/illusion-image-index)(画像はここには入れていません)

このファイルは `tools/build_catalog.py` が作ります。
