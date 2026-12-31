# Perception Conjectures

[English](#english) | [日本語](#日本語)

## English

A project in which a researcher and AI agents (Claude) worked together to find new hypotheses about vision. It was inspired by [Claude Conjectures](https://www.anthropic.com/conjectures).

**The entries here are conjectures that await testing, not discoveries. No experiments on humans or animals have been done.** "New" means that we did not find the idea in the literature we searched. Each page lists the search terms.

The main aim was to use a network based on the fly connectome ([FlyVis](https://github.com/TuragaLab/flyvis)) to find hypotheses that nobody has tested yet. The goal was to generate hypotheses, not to prove them. The search ended on 30 December 2026 with 1 hypothesis (the original target was five, with quality before number).

### Accepted conjectures (1)
| Number | Conjecture | Evidence level | Importance | Experiment proposed |
|---|---|---|---|---|
| [PC-004](conjectures/PC-004.md) | Networks that report motion direction more accurately show a larger rotating-snakes illusion | A | 2 of 5 | yes |

Evidence level: A = supported by analyses in this project / B = follows from published experiments / C = inferred from theory

**Paper on PC-004.** The evidence for PC-004 was rewritten as an independent study in English, with data, trained networks, and code: [real-motion-illusion](https://github.com/eijwat/real-motion-illusion). Please refer to that repository for the final analyses and numbers. The draft in `conjectures/PC-004/paper/` is an earlier Japanese version.

### Other candidates
rejected: 23, withdrawn: 10. The reasons are in `candidates/reviews/` and in the field `revision_note_ja` of each candidate.

### Contents
The documents other than this README are in Japanese.
- `HOWTO.md`: how we looked for hypotheses. `docs/protocol.md`: criteria and rules. `docs/theory_map.md`: existing theories. `docs/open_puzzles.md`: open questions. `docs/findings.md`: results we confirmed
- `candidates/`: candidates, reviews, and designs. `tools/`: tools for stimuli, models, and statistical power. `analysis/`: analyses
- Source of the illusion images: [illusion-image-index](https://github.com/eijwat/illusion-image-index) (the images are not included here)

Some working records that are not related to PC-004 have been left out of this public version.

---

## 日本語

AI による知覚法則の自律的発見。[Claude Conjectures](https://www.anthropic.com/conjectures) を参考に、
視覚についての「新しく、重要で、反証できる予想」を集めるプロジェクトです。

**ここにあるのは検証を待つ予想で、発見ではありません。人間や動物を対象にした実験はまだ一つも行っていません。**
「新しい」は「調べた範囲で見つからなかった」という意味です。検索した言葉は各ページに残しています。

大目標は、ハエのコネクトームの網を使って「まだだれも確かめていない」仮説を見つけ出すことです。
仮説探しは2026-12-30に完了しました。見つかった仮説は1個です(もとの目標は5個、品質重視)。

### 採用した予想(1)
| 番号 | 予想 | 証拠の段階 | 重要度 | 実験設計 |
|---|---|---|---|---|
| [PC-004](conjectures/PC-004.md) | 動きの向きを正しく言える網ほど、止まった蛇の錯視の量も大きい | A | 2 | あり |

証拠の段階: A = このプロジェクトの解析が支持 / B = 既存の実験結果から導かれる / C = 理論からの推測

**PC-004 の論文**: PC-004 の証拠は、独立した研究として英語でまとめ直しました。データ、学習済みの網、コードもあります: [real-motion-illusion](https://github.com/eijwat/real-motion-illusion)。最終的な解析と数字は、そちらを見てください。`conjectures/PC-004/paper/` の原稿は、その前の日本語版です。

### 保留(0)


### そのほかの候補
不採用 23、取り下げ 10。理由は `candidates/reviews/` と各候補の `revision_note_ja` にあります。

### 中身
- `HOWTO.md` 仮説の見つけ方 ・ `docs/protocol.md` 採用の条件と細かい決まり ・ `docs/theory_map.md` 既存理論 ・ `docs/open_puzzles.md` 未解決の謎 ・ `docs/findings.md` 確かめたこと
- `candidates/` 候補、審査、設計 ・ `tools/` 刺激、モデル、検出力の道具 ・ `analysis/` 解析
- 錯視画像のもと: [illusion-image-index](https://github.com/eijwat/illusion-image-index)(画像はここには入れていません)

PC-004 と関係のない作業記録の一部は、この公開版には入れていません。README のほかの文書は日本語です。

このファイルは `tools/build_catalog.py` が作ります。
