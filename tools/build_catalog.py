"""conjectures/decisions.json と候補・審査・設計の JSON から、カタログのページと README を作る。"""
import json, glob, os, collections
L=lambda p: json.load(open(p)) if os.path.exists(p) else None
D=L('conjectures/decisions.json')
TIER={'A':'A(このプロジェクトの解析が支持)','B':'B(既存の実験結果の組み合わせから導かれる)','C':'C(理論からの推測。直接の証拠はまだない)'}
H={'status_ja':'状態','stimulus_ja':'刺激','why_motion_ja':'なぜ運動か','conditions':'条件','selection_ja':'図の選び方','procedure_ja':'手順','fixation_ja':'固視','instruction_ja':'教示','measure_ja':'測るもの','analysis_ja':'解析','pilot_ja':'予備実験','predicted_result_ja':'予想どおりなら','rival_result_ja':'対立する理論が正しければ','rejection_ja':'判定','n_and_power_ja':'人数と検出力(模擬計算)','biggest_threat_ja':'一番の弱点','controls_ja':'統制','limitations_ja':'設計の限界','references':'文献','display_ja':'画面'}
def val(v):
    if isinstance(v,list): return '\n'.join('- '+val(x) for x in v)
    if isinstance(v,dict): return ' / '.join(f'{k}: {val(x)}' for k,x in v.items())
    return str(v)
def page(a):
    i=a['id']; c,r,d=L(f'candidates/{i}.json'),L(f'candidates/reviews/{i}.json'),L(f'candidates/designs/{i}.json')
    o=[f"# {a['pc']} {c['title_ja']}",f"*{c['title_en']}*",'',f"**状態**: 検証を待つ予想(人間の実験はまだ) ・ **証拠の段階**: {TIER[c['evidence_tier']]} ・ 候補番号 {i}",'',
       '## 予想',c['statement_ja'],'','## 正しければ何が変わるか',c['significance_ja'],'','## 根拠',c['rationale_ja'],'','## 予測']
    for n,p in enumerate(c['predictions'],1):
        g=lambda k: next((v for q,v in p.items() if q.startswith(k)),'')
        o+=[f"{n}. **操作**: {g('manip')}",f"   **測るもの**: {g('meas')}",f"   **予測**: {g('dir')}"]
    o+=['','## 対立する理論']+[f"- **{x['name']}**: {x['differs_ja']}" for x in c['rival_theories']]
    o+=['','## 何が出たら捨てるか',c['falsifier_ja'],'','## 限界',c['limitations_ja'],'','## 証拠と文献']
    o+=[f"- {e['claim_ja']} — {e['source']}"+('' if e['verified'] else ' **(未確認)**') for e in c['evidence']]
    o+=['','## 審査',f"重要度 {r['importance']}/5。{r['novelty_ja']}",'','**最も近い先行研究**']
    o+=[f"- [{p['citation']}]({p['url']}) — {p['difference_ja']}" for p in r['nearest_prior']]
    o+=['','**不利な点**: '+r['counterexamples_ja'],'','**メインの判断**: '+a['note_ja'],'','**検索した言葉**(見つからなかったことは、存在しない証明ではない)']+[f'- `{q}`' for q in r['search_queries']]
    o+=['','## 実験の設計']+([f'### {H.get(k,k)}\n{val(v)}' for k,v in d.items() if k!='id'] if d else ['まだ作っていない。'])
    open(f"conjectures/{a['pc']}.md",'w').write('\n'.join(o)+'\n'); return c,r,d
rows=[]
for a in D['accepted']:
    c,r,d=page(a); rows.append(f"| [{a['pc']}](conjectures/{a['pc']}.md) | {c['title_ja']} | {c['evidence_tier']} | {r['importance']} | {'あり' if d else 'まだ'} |")
dec={a['id'] for a in D['accepted']+D['on_hold']}; n=collections.Counter()
for f in sorted(glob.glob('candidates/C*.json')):
    c=L(f); r=L(f'candidates/reviews/{c["id"]}.json')
    n['取り下げ' if c.get('withdrawn') else '決定済み' if c['id'] in dec else {'reject':'不採用','revise':'修正中','accept':'判断待ち'}.get((r or {}).get('verdict'),'審査前')]+=1
hold=[f"- **{h['id']}** {L('candidates/'+h['id']+'.json')['title_ja']}: {h['note_ja']}" for h in D['on_hold']]
EN={'取り下げ':'withdrawn','不採用':'rejected','修正中':'under revision','判断待ち':'awaiting decision','審査前':'not yet reviewed'}
rows_en=[]
for a in D['accepted']:
    c,r,d=(L(f"candidates/{q}{a['id']}.json") for q in ('','reviews/','designs/')); rows_en.append(f"| [{a['pc']}](conjectures/{a['pc']}.md) | {c['title_en']} | {c['evidence_tier']} | {r['importance']} of 5 | {'yes' if d else 'not yet'} |")
open('README.md','w').write(f"""# Perception Conjectures

[English](#english) | [日本語](#日本語)

## English

A project in which a researcher and AI agents (Claude) worked together to find new hypotheses about vision. It was inspired by [Claude Conjectures](https://www.anthropic.com/conjectures).

**The entries here are conjectures that await testing, not discoveries. No experiments on humans or animals have been done.** "New" means that we did not find the idea in the literature we searched. Each page lists the search terms.

The main aim was to use a network based on the fly connectome ([FlyVis](https://github.com/TuragaLab/flyvis)) to find hypotheses that nobody has tested yet. The goal was to generate hypotheses, not to prove them. The search ended on 30 December 2026 with {len(rows)} hypothesis (the original target was five, with quality before number).

### Accepted conjectures ({len(rows)})
| Number | Conjecture | Evidence level | Importance | Experiment proposed |
|---|---|---|---|---|
{chr(10).join(rows_en)}

Evidence level: A = supported by analyses in this project / B = follows from published experiments / C = inferred from theory

**Paper on PC-004.** The evidence for PC-004 was rewritten as an independent study in English, with data, trained networks, and code: [real-motion-illusion](https://github.com/eijwat/real-motion-illusion). Please refer to that repository for the final analyses and numbers. The draft in `conjectures/PC-004/paper/` is an earlier Japanese version.

### Other candidates
{', '.join(f'{EN[k]}: {v}' for k,v in n.items() if k!='決定済み')}. The reasons are in `candidates/reviews/` and in the field `revision_note_ja` of each candidate.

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
仮説探しは2026-12-30に完了しました。見つかった仮説は{len(rows)}個です(もとの目標は5個、品質重視)。

### 採用した予想({len(rows)})
| 番号 | 予想 | 証拠の段階 | 重要度 | 実験設計 |
|---|---|---|---|---|
{chr(10).join(rows)}

証拠の段階: A = このプロジェクトの解析が支持 / B = 既存の実験結果から導かれる / C = 理論からの推測

**PC-004 の論文**: PC-004 の証拠は、独立した研究として英語でまとめ直しました。データ、学習済みの網、コードもあります: [real-motion-illusion](https://github.com/eijwat/real-motion-illusion)。最終的な解析と数字は、そちらを見てください。`conjectures/PC-004/paper/` の原稿は、その前の日本語版です。

### 保留({len(hold)})
{chr(10).join(hold)}

### そのほかの候補
{'、'.join(f'{k} {v}' for k,v in n.items() if k!='決定済み')}。理由は `candidates/reviews/` と各候補の `revision_note_ja` にあります。

### 中身
- `HOWTO.md` 仮説の見つけ方 ・ `docs/protocol.md` 採用の条件と細かい決まり ・ `docs/theory_map.md` 既存理論 ・ `docs/open_puzzles.md` 未解決の謎 ・ `docs/findings.md` 確かめたこと
- `candidates/` 候補、審査、設計 ・ `tools/` 刺激、モデル、検出力の道具 ・ `analysis/` 解析
- 錯視画像のもと: [illusion-image-index](https://github.com/eijwat/illusion-image-index)(画像はここには入れていません)

PC-004 と関係のない作業記録の一部は、この公開版には入れていません。README のほかの文書は日本語です。

このファイルは `tools/build_catalog.py` が作ります。
""")
print(len(rows),dict(n))
