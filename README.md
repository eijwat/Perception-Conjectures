# Perception Conjectures

AI による知覚法則の自律的発見。[Claude Conjectures](https://www.anthropic.com/conjectures) を参考に、
視覚についての「新しく、重要で、反証できる予想」を集めるプロジェクトです。

**ここにあるのは検証を待つ予想で、発見ではありません。人間や動物を対象にした実験はまだ一つも行っていません。**
「新しい」は「調べた範囲で見つからなかった」という意味です。検索した言葉は各ページに残しています。

大目標は、ハエのコネクトームの網を使って「まだだれも確かめていない」仮説を見つけ出すことです。
仮説探しは2026-12-30に完了しました。見つかった仮説は1個です(もとの目標は5個、品質重視)。

## 採用した予想(1)
| 番号 | 予想 | 証拠の段階 | 重要度 | 実験設計 |
|---|---|---|---|---|
| [PC-004](conjectures/PC-004.md) | 動きの向きを正しく言える網ほど、止まった蛇の錯視の量も大きい | A | 2 | あり |

証拠の段階: A = このプロジェクトの解析が支持 / B = 既存の実験結果から導かれる / C = 理論からの推測

## 保留(0)


## そのほかの候補
不採用 23、取り下げ 10。理由は `candidates/reviews/` と各候補の `revision_note_ja` にあります。

## 中身
- `HOWTO.md` 仮説の見つけ方 ・ `docs/protocol.md` 採用の条件と細かい決まり ・ `docs/theory_map.md` 既存理論 ・ `docs/open_puzzles.md` 未解決の謎 ・ `docs/findings.md` 確かめたこと
- `candidates/` 候補、審査、設計 ・ `tools/` 刺激、モデル、検出力の道具 ・ `analysis/` 解析
- 錯視画像のもと: [illusion-image-index](https://github.com/eijwat/illusion-image-index)(画像はここには入れていません)

このファイルは `tools/build_catalog.py` が作ります。
