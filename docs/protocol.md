# Perception Conjectures 進め方

ゴール: 「いままでになかった重要な仮説」を 100 個、カタログにする。
**数より重要さ(2026-12-24 エイジさんの方針):** ゴールは 100 個のまま、ただし品質重視。10 個でも重要なものは大事で、数が減っても問題ない。
数を満たすために採用の条件をゆるめない。迷う候補は採用しない。
流れ(ref/162731.png): データ → 探索AI・仮説AI・批判AI・実験設計AI → 人間の実験 → 結果を戻して再探索。
人間による検証はまだ行っていない。カタログに載るのは「検証を待つ予想」であって、発見ではない。

## 役割
| 役 | 仕事 | 書く場所 |
|---|---|---|
| 探索AI | 画像と表から幾何学的・統計的規則性を見つける | `analysis/explorer/`、大きい出力は `data/analysis/` |
| 仮説AI | 異なる錯視をまとめて説明する原理を提案する | `candidates/Cxxxx.json` |
| 批判AI | 先行研究・反例・既存理論と突き合わせ、採否を付ける | `candidates/reviews/Cxxxx.json` |
| 実験設計AI | 仮説と対立理論を分ける新しい刺激と実験を設計する | `candidates/designs/Cxxxx.json` |
| メイン | 統合・重複の整理・最終判断・公開 | `conjectures/` |

## 採用の条件(全部を満たす)
1. **反証できる**: 操作する量、測る量、予測の向きがあり、何が出たら捨てるかが書いてある。
2. **新しい**: 主張そのものを Web で検索し、最も近い先行研究を挙げ、違いを1文で言える。
   「見つからなかった」は「存在しない」ではない。検索語を必ず残す。
3. **重要**: 正しければ、既存理論の1つ以上が変わるか、別々の錯視が1つにまとまる。パラメーターの微調整は不可。
4. **独立**: ほかの候補の言い換え・特殊例ではない。
5. **正直**: 証拠の段階を偽らない。文献は実際に開いて確かめたものだけを `verified: true` にする。

## 証拠の段階
- A: このプロジェクトで再現できる解析が支持する(スクリプトと数値がある)
- B: 既存の実験結果を組み合わせると導かれる(確認した文献がある)
- C: 理論からの推測(まだ直接の証拠がない)

## 候補の形式 (JSON)
id, title_ja, title_en, statement_ja(1〜3文の主張), significance_ja, rationale_ja, unifies(錯視名の配列),
predictions(配列: 操作・測定・向き), rival_theories(配列: name, differs_ja), falsifier_ja,
evidence_tier(A/B/C), evidence(配列: claim_ja, source, verified), limitations_ja, categories(G L C M D K A I F R X)

批判の形式: id, verdict(accept / revise / reject), novelty_ja, nearest_prior(配列: citation, url, difference_ja, verified),
search_queries(配列), counterexamples_ja, importance(1-5), required_changes_ja

設計の形式: id, stimulus_ja, conditions, measure_ja, predicted_result_ja, rival_result_ja, n_and_power_ja, controls_ja

## データの約束
- 兄弟のデータ(`~/Claude/illusions`、hdd5〜8)は**読むだけ**。DB は `file:...?mode=ro` で開く。
- `no_ai_input` の絵(Michael Bach)は使わない。`no_redistribution` の画像はリポジトリーに入れない。
- 収集の偏り(北岡作品が多い、縮小版、作品の別版)を必ず考える。`in_classification=1`・`work_rep=1` を基本にし、
  作者をまたいで成り立つかを確かめる。画像の統計は「人の知覚の測定値」ではない。
- 集めた情報は `data/`(DISK02)へ。写しは `tools/backup.sh` で DISK03 へ。

## 追加の決まり(2026-12-24、C0033 の不採用から)
候補を提出する前に、対立する説それぞれについて、いちばんよくできた模型を作る(文中で名指しした説だけでなく、同じ予測を出しうる説も)。その模型が同じ予測を出せるなら、提出しない。確かめた計算は `candidates/calc/` に置く。
メインは、式の正しさだけでなく、「当たったら何が捨てられるか」も点検してから審査に回す。

## 出発点の論文は、実験の前に本文を読む(2026-12-24 追加)
C0028 では、2つの実験(450種)を終えたあとで、出発点の論文(Corney & Lotto 2007)の本文に、主文とほぼ同じ説明があると分かった。これからは:
- 候補の出発点になった論文は、**提出の前に**仮説AIが、**審査のときに**批判AIが、本文の結果と考察を読む。とくに著者自身の「なぜそうなるか」の説明を抜き出し、候補の主文と並べて書く。
- 本文が手に入らないときは、そう書く。要旨だけで「新しい」と判定した候補には、計算や実験の時間を使わない。

## 探すときの範囲(2026-12-24 追加)
`find /` や `grep -r /` のように機械全体をたどる命令は使わない。DISK01 など、触れない約束の場所まで進むため。探す場所(このプロジェクト、`data/`、`~/Claude/illusions` など)を必ず書き、外の装置へは進まない(`-xdev`)。
