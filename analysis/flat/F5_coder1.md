# F5 数え手1の結果: どの量が、どの量を、狂わせるか(2026-12-25)
決まりは `FLAT5.md`。もう一人の数え手の結果は見ていない。解釈は書かない。
表のもと: `data/analysis/flat5/coder1.csv`(1行 = 1種類×1欄。原文つき)。

## 0. 何を読んだか
- `f5_text.py` の選び方で、作者の上限をはずすと4,879件。
- **このうち55件は「AIに入れない」の印がついた画像。`f5_text.py` は印を計算しているが、はずしていない。** 私は読まずにはずし、4,829件を使った。
- 4,829件の全文は読んでいない。量の言葉と、比べる言葉(より、すると、when など)の両方がある3,083件に機械でしぼった。
  - 北岡さんのページの前半、Visiome、viperlib、NTT、illusionsindex、Anstis、新井、commons などは、しぼった分を長さを切りながらすべて読んだ。
  - 北岡さんの残りと、moillusions・openverse は、見え方の言葉でもう一度しぼった行だけを読んだ。moillusions(1,265件)は、本文の多くが見えの説明ではなく、読みが一番浅い。
  - そのあと、空いていた欄を中心に、量の言葉で全件を検索した。
- だから、**数は「少なくともこれだけある」という下限**。空いた欄は「私が見つけなかった」という意味で、「ない」ではない。

## 1. 数えた決まり
- 認めた組: 158件(確か 137、弱い 21)。
- 「確か」= A を変えた時(または対の図の片方)で見えが変わる、と記述にある。「弱い」= 比べてはいるが、ほかの量も一緒に変わる、または書き方があいまい。
- 同じ錯視のくり返しは1種類。一つの錯視で原因が二つ書かれている時(サイクロン錯視など)は、欄ごとに1種類。
- 作者は、記述・作者欄・錯視の名前に出る人。同じ人が入る組は、つないで1と数えた。分からないものは「不明」とし、作者の数に入れない。元の図を作った人とは限らない。
- 「間隔」は物と物のあいだと、並びの密度。「傾き」は線の傾きのほか、**図全体の向き(さかさま・左右反転)も入れた**。「位置」は、置く場所のほか、**見る場所(中心か周辺か)も入れた**。

### 足した量と理由
| 足した量 | 理由 |
|---|---|
| 彩度 | 依頼の一覧にある。色相と分けて数えた |
| 動きの有無 | 止まった図が動く、動く図が止まる。「向き」にも「速さ」にも入らない |
| 見える・消える | 点や縁が消える。輪郭だけでなく、物ごと消える |
| 視線・顔の印象 | 目の向きや表情が変わる記述が多く、ほかのどの量でもない(ほぼ B だけ) |
| 見る距離・細かさ | 図ではなく見る側を変える。ぼけ・画像の細かさと分けられなかった(A だけ) |

「つながり」には、遮蔽(ほかの物の後ろに隠れる)を含めた。

## 2. 表(行 = 原因 A、列 = 狂う量 B)
数字は種類の数。「3+1」は、確か3・弱い1。「記」は、束では見つからず、私の記憶で補えるもの。「・」は、どちらもない。

| A \ B | 明 | 色 | 彩 | 傾 | 曲 | 大 | 間 | 位 | 動有 | 動向 | 速 | 奥 | 輪 | 消 | 図地 | 個 | 順 | つな | 形 | 時 | 顔 | 距離 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 明 明るさ | 6 | ・ | 1 | 1 | 2 | 3 | 1 | 2 | 2 | 3 | 2 | 2+1 | 記 | 1+1 | 記 | ・ | ・ | 1 | 1 | 記 | 2 | ・ |
| 色 色相 | 1+1 | 7 | ・ | 1 | ・ | 0+1 | ・ | ・ | 1 | ・ | 1+1 | 1+1 | ・ | 1 | ・ | ・ | ・ | 記 | ・ | 1 | ・ | ・ |
| 彩 彩度 | 1 | 1 | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ |
| 傾 傾き | 2 | 1+2 | ・ | 2+1 | 1 | 5 | ・ | 0+1 | 1 | 1 | ・ | 2 | 1 | 0+1 | 記 | ・ | ・ | ・ | 1 | ・ | 3 | ・ |
| 曲 曲がり | 1 | ・ | ・ | ・ | 記 | 0+1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | 記 | ・ | ・ | ・ | ・ | ・ | ・ | ・ |
| 大 長さ・大きさ | ・ | 2 | ・ | 1 | ・ | 6 | ・ | ・ | 2 | ・ | 記 | 記 | ・ | ・ | 記 | 記 | ・ | ・ | ・ | 記 | 1 | ・ |
| 間 間隔 | ・ | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | 2 | ・ | ・ | ・ | 記 | ・ | 記 | ・ | 記 | ・ | ・ |
| 位 位置 | 0+1 | ・ | 1 | 1 | ・ | 4 | 1 | 記 | 1 | 1 | ・ | 1 | ・ | ・ | ・ | ・ | 記 | ・ | ・ | ・ | 2 | ・ |
| 動有 動きの有無 | 1 | 0+1 | ・ | ・ | 1 | 1 | ・ | 0+1 | 2 | ・ | 0+1 | 1 | ・ | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ |
| 動向 動きの向き | ・ | 0+1 | ・ | ・ | ・ | ・ | ・ | 1 | ・ | 2 | 1 | 1 | ・ | ・ | ・ | ・ | ・ | 記 | ・ | ・ | ・ | ・ |
| 速 速さ | ・ | 1 | ・ | ・ | ・ | 記 | ・ | ・ | ・ | ・ | 記 | ・ | ・ | ・ | ・ | ・ | ・ | 1 | ・ | 記 | ・ | ・ |
| 奥 奥行き・凹凸 | 記 | 記 | ・ | 1 | ・ | 3 | ・ | 1 | 1 | 記 | ・ | 記 | ・ | ・ | ・ | ・ | ・ | 記 | ・ | ・ | ・ | ・ |
| 輪 輪郭の有無 | 2 | 記 | ・ | ・ | ・ | 1 | ・ | 0+1 | ・ | ・ | ・ | ・ | 記 | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ |
| 消 見える・消える | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ |
| 図地 図と地 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | 0+1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ |
| 個 個数 | ・ | ・ | ・ | 0+1 | ・ | 1 | ・ | ・ | 1 | ・ | ・ | ・ | ・ | ・ | ・ | 記 | ・ | ・ | ・ | 記 | ・ | ・ |
| 順 順番 | 1 | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | 記 | ・ | ・ |
| つな つながり・遮蔽 | ・ | ・ | ・ | ・ | ・ | 1 | ・ | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | 記 | ・ | ・ | ・ | ・ | ・ | ・ |
| 形 形 | ・ | ・ | ・ | 0+1 | ・ | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | 記 | ・ | 1 | ・ |
| 時 時間 | 記 | ・ | ・ | ・ | ・ | 記 | ・ | 1 | 1 | 1 | ・ | ・ | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ |
| 顔 視線・顔の印象 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ | ・ |
| 距離 見る距離・細かさ | ・ | 1 | ・ | 1 | ・ | ・ | ・ | ・ | ・ | ・ | ・ | 1 | ・ | ・ | ・ | ・ | ・ | ・ | 1 | ・ | 1 | ・ |

列の名: 明 = 明るさ、色 = 色相、彩 = 彩度、傾 = 傾き、曲 = 曲がり、大 = 長さ・大きさ、間 = 間隔、位 = 位置、動有 = 動きの有無、動向 = 動きの向き、速 = 速さ、奥 = 奥行き・凹凸、輪 = 輪郭の有無、消 = 見える・消える、図地 = 図と地、個 = 個数、順 = 順番、つな = つながり・遮蔽、形 = 形、時 = 時間、顔 = 視線・顔の印象、距離 = 見る距離・細かさ。

### 合計
| 量 | A として(種類) | 行き先の数 | B として(種類) | 来る元の数 |
|---|---|---|---|---|
| 明るさ | 32 | 15 | 17 | 9 |
| 色相 | 18 | 9 | 19 | 10 |
| 彩度 | 3 | 3 | 3 | 3 |
| 傾き | 25 | 13 | 11 | 9 |
| 曲がり | 2 | 2 | 4 | 3 |
| 長さ・大きさ | 12 | 5 | 28 | 12 |
| 間隔 | 3 | 2 | 2 | 2 |
| 位置 | 13 | 9 | 9 | 8 |
| 動きの有無 | 10 | 9 | 13 | 10 |
| 動きの向き | 6 | 5 | 9 | 6 |
| 速さ | 2 | 2 | 6 | 4 |
| 奥行き・凹凸 | 6 | 4 | 13 | 8 |
| 輪郭の有無 | 5 | 4 | 2 | 2 |
| 見える・消える | 0 | 0 | 6 | 5 |
| 図と地 | 1 | 1 | 0 | 0 |
| 個数 | 3 | 3 | 0 | 0 |
| 順番 | 3 | 3 | 0 | 0 |
| つながり・遮蔽 | 2 | 2 | 2 | 2 |
| 形 | 3 | 3 | 3 | 3 |
| 時間 | 4 | 4 | 1 | 1 |
| 視線・顔の印象 | 0 | 0 | 10 | 6 |
| 見る距離・細かさ | 5 | 5 | 0 | 0 |

## 3. 欄ごとの種類・作者・原文
番号は、錯視データベースの item_id。原文は、記述からの切り抜き。

**明るさ → 明るさ** 種類 6、作者 5(ほかに作者不明 2)
種類: 明るさの対比、明るさの同化、チェッカーシャドー、ログヴィネンコ錯視、縁の明るさによる塗り分け(新井のエッジ錯視、COC効果を含む)、ホワイト効果
- 44646(ntt)「黒円の中にある灰色のほうが、白円の中の灰色よりも明るくみえます」
- 6819(visiome)「appears to be darker when dark thin lines are placed in front of it, while it appears to be lighter when light thin lines are placed」

**明るさ → 彩度** 種類 1、作者 1
種類: ハント効果
- 532(commons)「the appearance of colourfulness increases with luminance」

**明るさ → 傾き** 種類 1、作者 1
種類: カフェウォール錯視が起きない輝度条件
- 12984(kitaoka)「白の水平線ははっきりと傾いては見えない」

**明るさ → 曲がり** 種類 2、作者 2
種類: 佐々木の彎曲錯視、等輝度で線の端が曲がる(curve induction)
- 16592(kitaoka)「右の図では、灰色の円と接するところを頂点として内向きに曲がって見える」
- 7016(visiome)「when the line segments and their background are isoluminant」

**明るさ → 長さ・大きさ** 種類 3、作者 2(ほかに作者不明 1)
種類: 光滲(こうしん)、ブルノリの円、マッハの帯の大きさ錯視
- 24965(kitaoka)「白の正方形が黒の正方形よりも大きく見える」
- 58(commons)「appears to shrink when the colors of the gradient are inverted」

**明るさ → 間隔** 種類 1、作者 1
種類: フレーザー錯視のダイヤモンドの距離錯視
- 13741(kitaoka)「右半分の方が長く見える」

**明るさ → 位置** 種類 2、作者 2
種類: 背景の明るさによる長方形の位置ずれ(止まった図)、Bouncing Brains
- 27738(kitaoka)「the luminance in the background is darker, the central rectangles appear to shift inward more largely」
- 46260(ioty)「The perceived location of the separation between light and dark regions changes as the background is modulated」

**明るさ → 動きの有無** 種類 2、作者 2
種類: グラデーションが消えると動く、サイクロン錯視(点と線のコントラスト)
- 46248(ioty)「This gradient-offset induced motion does not occur for equiluminant color-defined gradient offsets」
- 6997(visiome)「The illusion is more pronounced when the luminance contrast between the dots and the lines is higher」

**明るさ → 動きの向き** 種類 3、作者 2
種類: 背景の明るさを変えると内外に動く、蛇の回転型(暗い所で逆回り)、Split Dots(二つの点のコントラスト)
- 27741(kitaoka)「When the luminance in the background increases, the central rectangles appear to be moving inward」
- 23431(kitaoka)「印刷物を暗いところで見ると逆方向に回転して見える」

**明るさ → 速さ** 種類 2、作者 2
種類: フットステップ錯視、キックバック錯視
- 41925(anstis)「explained as a difference in perceived speed depending on edge contrast」
- 16392(kitaoka)「細いピンストライプと長方形の輝度が離れると、キックバック錯視が現れる」

**明るさ → 奥行き・凹凸** 種類 3、作者 2
種類: プルフリッヒ効果、色立体視の背景を白にする、マッハの環〔弱〕
- 12163(kitaoka)「左目に減光フィルターを付けると、左向きに移動するのドットは手前に見え」
- 24963(kitaoka)「tend to see the red BEHIND the blue when the background is white」

**明るさ → 見える・消える** 種類 2、作者 2
種類: 低コントラストの縁の消失、トロクスラー効果〔弱〕
- 46466(joi)「The other two line segments of high contrast hardly appear to extinguish」
- 6879(visiome)「surrounded by an isoluminant or similar-luminance background with a smooth border tend to disappear in the peripheral vision」

**明るさ → つながり・遮蔽** 種類 1、作者 3
種類: 視覚的ファントム(縞の明暗と遮蔽物の明るさ)
- 6827(visiome)「is occluded by a bright (light) occluder, the bright (light) regions of the grating appear to cross in front of the occluder」
- 6826(visiome)「is occluded by a dark occluder, the dark regions of the grating appear to cross in front of the occluder」

**明るさ → 形** 種類 1、作者 1
種類: 曲がり盲
- 9632(visiome)「when the line is painted with black and white on the gray background and the color switches at the turning point」
- 12301(kitaoka)「明の部分と暗の部分の位置によって形が異なって見える」

**明るさ → 視線・顔の印象** 種類 2、作者 2
種類: 充血錯視(白目の暗さ)、アイシャドーと視線
- 27647(kitaoka)「白目の部分を暗くすると、暗くした方向に視線がずれて見える」
- 29036(kitaoka)「視線方向は暗いアイシャドーと明るいアイラインとは反対方向に」

**色相 → 明るさ** 種類 2、作者 2
種類: ヘルムホルツ-コールラウシュ効果(色相)、動く縁の長波長色・短波長色〔弱〕
- 147(commons)「"warm" colours like red and violet have higher perceived luminance than colours with other hues but the same luminance」
- 30235(kitaoka)「長波長色が多数派のエッジに現れる時、明るく見える」

**色相 → 色相** 種類 7、作者 5(ほかに作者不明 2)
種類: 色の対比、色の同化、ムンカー錯視、水彩錯視(縁の色)、色の残像・継時対比、見えない色の扇からの対比色(回転円盤)、目の色の恒常性・色かぶり
- 6835(visiome)「the patch appears to be tinted in the opponent color of the surrounding field」
- 6836(visiome)「The gray background with blue lines appears to be bluish while the gray background with yellow lines appears to be yellowish」

**色相 → 傾き** 種類 1、作者 1
種類: 色収差依存の傾き錯視
- 10579(kitaoka)「上のブロックでは、時計回りに水平のエッジが傾いて見える」
- 10568(kitaoka)「上のブロックでは、反時計回りに水平のエッジが傾いて見える」

**色相 → 長さ・大きさ** 種類 1、作者 1
種類: COC型の色コラム幅〔弱〕
- 23727(kitaoka)「黄色く見えるコラムは青く見えるコラムよりも幅が広く見える」

**色相 → 動きの有無** 種類 1、作者 1
種類: 歯車錯視(歯に色)
- 7005(visiome)「disappears when some of the cogs are colored」

**色相 → 速さ** 種類 2、作者 1
種類: 等輝度の色によるフットステップ・キックバック、赤青は白黒より速い〔弱〕
- 24184(kitaoka)「速度が速くなったり遅くなったりして見える。本図の色は、sRGB上は同じ輝度」
- 24058(kitaoka)「同じ速度であるが、赤青の方が白黒より速く拡大・縮小運動をするように見える」

**色相 → 奥行き・凹凸** 種類 2、作者 1(ほかに作者不明 1)
種類: 色立体視、緑と紫の凹凸(Upside down)〔弱〕
- 24962(kitaoka)「the red heart appears to float in front of the blue surround (upper panel) while the blue heart appears to sink behind the red surround」
- 26868(kitaoka)「green squares appear to be convex more frequently than purple ones」

**色相 → 見える・消える** 種類 1、作者 1
種類: 同じ色の標的が消える(ムンカー)
- 45883(novick)「When the target color is exactly the same as one of the foreground colors, one of the targets disappears」

**色相 → 時間** 種類 1、作者 1
種類: 錯視的フラッシュ
- 24198(kitaoka)「光る現象の知覚は赤の方が早くて青の方が遅い」

**彩度 → 明るさ** 種類 1、作者 1
種類: 飽和度の高い画像は明るい
- 29349(kitaoka)「対応する各画素の輝度は同じ２つの画像であるが、飽和度の高いカラー画像の方が明るく見える」

**彩度 → 色相** 種類 1、作者 1
種類: ムンカー錯視(中央の彩度を下げる)
- 45872(novick)「Desaturating the central colors helps increase the effect of the context colors」

**彩度 → 彩度** 種類 1、作者 0(ほかに作者不明 1)
種類: 彩度対比
- 6839(visiome)「surrounded by a field that is of the same color but of stronger saturation, the patch appears to be tinted less vivid」

**傾き → 明るさ** 種類 2、作者 2
種類: 棚の影錯視(上下反転)、るくるんとカンちゃんの錯視(左右反転)
- 6967(visiome)「Two shelves are the identical pictures except having performed flip vertical. However, upward shadows look darker than downward shadows」
- 19660(kitaoka)「左から当たっているように見える画像（下段）の方がその左右反転画像（上段）よりも明るく見える」

**傾き → 色相** 種類 3、作者 3
種類: マッカロー効果、縞の残像に縦線を重ねる〔弱〕、黒青錯視(図を回す)〔弱〕
- 31557(illusionsindex)「the horizontal white stripes appear tinged red, while the vertical stripes appear green」
- 41952(anstis)「After adapting to this plaid, vertical black test lines make the afterimage look yellow」

**傾き → 傾き** 種類 3、作者 3
種類: ツェルナー錯視、フレーザー錯視、傾いて見えるスカイツリー(道路)〔弱〕
- 45009(arai)「平行な水平線に図のように短い斜線を加えると傾いて見える」
- 6823(visiome)「appear to tilt in the same orientation as the oblique line segments」

**傾き → 曲がり** 種類 1、作者 2
種類: ヘリング錯視・ヴント錯視
- 31526(illusionsindex)「When the blue lines are present the red lines appear to be bowed outwards」
- 31641(illusionsindex)「The two red vertical lines appear to be curved inwards, despite actually being straight」

**傾き → 長さ・大きさ** 種類 5、作者 9
種類: ミュラー・リヤー錯視、垂直水平錯視、ヘルムホルツの正方形、シェパードのテーブル、さかさま顔の過大視(顔・手・文字Sを含む)
- 44776(ntt)「水平線から斜め線をとれば、錯視効果が消えてしまうことがわかります」
- 31630(illusionsindex)「The vertical line appears longer than the horizontal line, even though both are of the same length」

**傾き → 位置** 種類 1、作者 1
種類: うっせぇわ錯視(ポッゲンドルフ型)〔弱〕
- 16628(kitaoka)「斜めの輪郭を持つ像の背後へ左右に配された文字列は、一側で他側に比べ少し上に見える」

**傾き → 動きの有無** 種類 1、作者 0(ほかに作者不明 1)
種類: 顔ガクガク錯視(さかさま)
- 18616(kitaoka)「さかさま顔では弱い（右図）ので、顔特有の錯視であろう」

**傾き → 動きの向き** 種類 1、作者 1
種類: 背景の縞の向きと点の動き
- 46178(ioty)「slide vertically when the background stripes are vertical, and horizontally when the stripes are horizontal」

**傾き → 奥行き・凹凸** 種類 2、作者 2
種類: クレーター錯視・陰影の凹凸、ビーチボールの錯視
- 44694(ntt)「回転した後は、もはや凹んでは見えず、逆にでっぱって見えます」
- 26532(kitaoka)「横縞のボール（左）の方が縦縞のボール（右）よりも前後に膨らんで見える」

**傾き → 輪郭の有無** 種類 1、作者 1
種類: カニッツァ図形(欠けた円の向き)
- 44847(ntt)「赤い円の向きが変わると主観的輪郭は消えてしまいます」

**傾き → 見える・消える** 種類 1、作者 0(ほかに作者不明 1)
種類: 斜め効果(ネオン色拡散)〔弱〕
- 20937(kitaoka)「When the inducing grating is vertical or horizontal, the illusory patches of neon color spreading are observed well」

**傾き → 形** 種類 1、作者 2
種類: オービソン錯視(ルキーシュ図形を含む)
- 31579(illusionsindex)「you can see when you hover the cursor over the image which removes the blue lines」
- 44791(ntt)「背景が消えると、赤い図形が正方形であることがはっきりわかります」

**傾き → 視線・顔の印象** 種類 3、作者 2
種類: サッチャー錯視、横にすることによる視線方向の錯視、横顔輻輳錯視
- 18774(kitaoka)「図をさかさまにして見る（下図）と、かなり奇妙な顔になっていることがわかる」
- 18672(kitaoka)「右の画像は左の画像を90度回転させたものである」

**曲がり → 明るさ** 種類 1、作者 0(ほかに作者不明 1)
種類: ヘルマン格子(線をくねらせる)
- 50702(viperlib)「The illusory spots of the Hermann grid disappear totally if a simple wiggle is introduc」

**曲がり → 長さ・大きさ** 種類 1、作者 1
種類: オッペル錯視(弧の向き)〔弱〕
- 6945(visiome)「If the positions of the red arcs are reversed, the illusory effect reverses」

**長さ・大きさ → 色相** 種類 2、作者 2
種類: 泡の大きさと残像の色(Caught Inside A Bubble)、表示の大きさと並置混色
- 46110(ioty)「the colors of the bubbles appear to be completely different, depending on the size of the bubble」
- 25304(kitaoka)「In a large display, the left letter "R" and the right background appear to be black, whereas in a smal display they appears to be red」

**長さ・大きさ → 傾き** 種類 1、作者 1
種類: カフェウォール錯視(灰色線の太さ)
- 45118(arai)「カフェウォール錯視の水平の灰色の線幅を広くすると，見かけの傾きが逆になります」

**長さ・大きさ → 長さ・大きさ** 種類 6、作者 6
種類: エビングハウス錯視、デルブーフ錯視、ボールドウィン錯視、サルコーネの十字、太さの錯視(エビングハウス風・下線)、北岡の大きさ錯視
- 6811(visiome)「When a circle is surrounded by larger circles, the circle appears to be smaller than it is」
- 6830(visiome)「A circle appears to be larger than it is when it is surrounded by a slightly larger circle」

**長さ・大きさ → 動きの有無** 種類 2、作者 3
種類: Ticktack pacmen(背景線の長さ)、サイクロン錯視(点の大きさ)・蛇の回転(小さく印刷)
- 6904(visiome)「If the background line segments are shorter than the edges, illusion does not occur」
- 6997(visiome)「and when the dots are larger」

**長さ・大きさ → 視線・顔の印象** 種類 1、作者 1
種類: 図の大きさによる視線方向錯視
- 18553(kitaoka)「絵としては同じ図で大きさが異なるだけであるが」

**間隔 → 色相** 種類 1、作者 1
種類: 遠隔色対比と近い所の同化
- 11657(kitaoka)「赤い線がある程度青い線より離れたところに置かれると、青の補色の黄色味がかって見える」
- 11663(kitaoka)「離れてはいるが近くに置かれると、青味がかって見える」

**間隔 → 奥行き・凹凸** 種類 2、作者 2
種類: 市松の帯の幅と膨らみ、密な領域が手前に見える
- 42242(archimedeslab)「as the bands become thinner, the perceived curvature reverses, creating the impression of a contracting or receding surface」
- 29970(kitaoka)「密の領域が手前に見える」

**位置 → 明るさ** 種類 1、作者 1
種類: チェッカーシャドー(配置をかえる)〔弱〕
- 19753(kitaoka)「上のような配置だと、AとBはあまり違って見えないが」

**位置 → 彩度** 種類 1、作者 1
種類: 周辺視で青が白っぽい・中心で鮮やか
- 13906(kitaoka)「they become more white when seen in the periphery」
- 13909(kitaoka)「Blue circles appear to be enhanced in saturation when seen in the central vision」

**位置 → 傾き** 種類 1、作者 0(ほかに作者不明 1)
種類: カフェウォール錯視(升のずらし)
- 47459(benricho)「四角い升を上下で互い違いにするとそれだけで歪んで見えます」

**位置 → 長さ・大きさ** 種類 4、作者 5
種類: ポンゾ錯視、ジャストロー錯視、目の位置と口の位置の大きさ、周辺視で小さく見える(Ben diagram)
- 6800(visiome)「The object nearer to the apex appears to be larger than the other of the same size」
- 6834(visiome)「the inner one appears to be larger than the outer one」

**位置 → 間隔** 種類 1、作者 2
種類: static displacement型の間隔の錯視(縞の縁との位置)
- 16562(kitaoka)「The connections are inverted. The spacing between the upper two rectangles appears to be shorter」
- 46505(joi)「The static displacement illusion proposed by Gregory and Heard」

**位置 → 動きの有無** 種類 1、作者 0(ほかに作者不明 1)
種類: 周辺視だけで動く
- 51685(viperlib)「Part of this figure appears to move when in peripheral vision」

**位置 → 動きの向き** 種類 1、作者 1
種類: リバースファイの周辺視での逆回り
- 23670(kitaoka)「右のリングは周辺視では時計回りに回転して見える」

**位置 → 奥行き・凹凸** 種類 1、作者 0(ほかに作者不明 1)
種類: 影の位置と球の浮き
- 12839(kitaoka)「影の位置が違うだけなのだが上図では球が浮いて見える」

**位置 → 視線・顔の印象** 種類 2、作者 3
種類: 瞳孔・顔の輪郭の位置と視線、目の位置と表情
- 23036(kitaoka)「２つの顔の違いは、黒目の中の瞳孔の位置だけである」
- 6953(visiome)「just a slight displacement of the positions of the eyes inwards or outwards can affect the perceived emotions in faces」

**動きの有無 → 明るさ** 種類 1、作者 1
種類: 動くホワイト効果
- 6908(visiome)「appear to scintillate when they are moved across the inducing black-and-white grating」

**動きの有無 → 色相** 種類 1、作者 1
種類: 注意を引く動きで円全体に色〔弱〕
- 46170(ioty)「you see the whole disk as having a uniform color」

**動きの有無 → 曲がり** 種類 1、作者 2
種類: ゴムの鉛筆・箸の翼
- 6791(visiome)「A pencil appears to be curved like rubber when it is wiggled」
- 6905(visiome)「appears to be distorted by vertical motion」

**動きの有無 → 長さ・大きさ** 種類 1、作者 0(ほかに作者不明 1)
種類: 息をする正方形
- 33556(moillusions)「It appears to grow and shrink in its roatation」

**動きの有無 → 位置** 種類 1、作者 0(ほかに作者不明 1)
種類: フラッシュラグ〔弱〕
- 51489(viperlib)「When a brief flash is presented adjacent to a moving stimulus, the flash appears to lag」

**動きの有無 → 動きの有無** 種類 2、作者 3
種類: 誘導運動(逆フットステップ・背景のノイズ・白目運動を含む)、追いかけ目で背景の動きが弱まる
- 46258(ioty)「the illusion does not occur when the background consists of static random noise」
- 46223(ioty)「the expanding/contracting motion in the background appears to be attenuated」

**動きの有無 → 速さ** 種類 1、作者 1
種類: 追いかける輪の外側が速い〔弱〕
- 6993(visiome)「the outer object is perceived moving faster than the inner object」

**動きの有無 → 奥行き・凹凸** 種類 1、作者 0(ほかに作者不明 1)
種類: 運動奥行き効果(影絵)
- 30569(kitaoka)「シルエットを動かすと、より生き生きとした立体物が知覚される」

**動きの有無 → 見える・消える** 種類 1、作者 2
種類: 変化が見えなくなる(silencing、変わる顔)
- 46189(ioty)「When the ring begins to rotate, the dots suddenly appear to stop changing」
- 46183(ioty)「When the dot is moving, morphing can hardly be seen」

**動きの向き → 色相** 種類 1、作者 1
種類: Splitting Colors(流れる向き)〔弱〕
- 46113(ioty)「while the same stripe, flanked by a red/cyan pattern drifting to the right, suddenly looks yellow and blue」

**動きの向き → 位置** 種類 1、作者 1
種類: 錯視的運動による位置ズレ
- 20644(kitaoka)「the left ring appears to tilt counterclockwise slightly while the right one clockwise」

**動きの向き → 動きの向き** 種類 2、作者 2
種類: 運動残効(錯視的運動の残効を含む)、箸の錯視・8の字の輪
- 29871(kitaoka)「反時計回りに回転して見える。この運動残効は、放射パターンの実運動の反対方向ではなく、灰色のスポークの錯視的運動の反対方向に起る」
- 42159(anstis)「So local gaps control the global percept」

**動きの向き → 速さ** 種類 1、作者 1
種類: 回る輪の地の動き
- 42155(anstis)「in the same direction as the rings (rings appear to move very fast」

**動きの向き → 奥行き・凹凸** 種類 1、作者 1
種類: 影の動きと立方体の浮き
- 735(commons)「only its shadow changes its direction on lift-off」

**速さ → 色相** 種類 1、作者 0(ほかに作者不明 1)
種類: 速く回すと色が見える
- 34080(moillusions)「The spinner needs to spin very fast in order for you to see the illusory colors」

**速さ → つながり・遮蔽** 種類 1、作者 1
種類: 回る格子が小さい格子に分かれる
- 39135(moillusions)「seen rotating at a certain speed will appear to group itself into smaller grids」

**奥行き・凹凸 → 傾き** 種類 1、作者 1
種類: 斜塔錯視(両眼立体視)
- 27784(kitaoka)「上辺が奥に見える場合、斜塔錯視が強められる。上辺が手前に見える場合は、斜塔錯視は弱くなる」

**奥行き・凹凸 → 長さ・大きさ** 種類 3、作者 4
種類: 両眼立体視の大きさの恒常性、シュレーダーの階段の大きさ(見えの反転)、絵の奥行きと大きさ(月・廊下・ケーキ)
- 27785(kitaoka)「手前に見える筒は奥の筒より網膜像を知覚したもの（近刺激を知覚したもの）としても小さく見える」
- 22971(kitaoka)「その小さく見える程度は反転図形の見えに依存していて」

**奥行き・凹凸 → 位置** 種類 1、作者 1
種類: 遠近法的ポッゲンドルフ錯視(両眼立体視)
- 27791(kitaoka)「月は延長線よりも左にあるように見えるが、上の図よりは変位が少ない」

**奥行き・凹凸 → 動きの有無** 種類 1、作者 0(ほかに作者不明 1)
種類: 顔ガクガク錯視(両眼立体視)
- 25391(kitaoka)「他の部分とは異なる奥行きに示すと、ガクガク感は減少する」

**輪郭の有無 → 明るさ** 種類 2、作者 2
種類: エーレンシュタイン図形(中心に円を足す)、半月錯視(縁を消す順応)
- 47478(benricho)「中心に円を足してみると、中心は明るく見えなくなる」
- 42058(anstis)「not only has the left edge of the disk disappeared, but also a brightness gradient is apparent」

**輪郭の有無 → 長さ・大きさ** 種類 1、作者 1
種類: 縁が出る・消えると円がふくらむ
- 46496(joi)「Disks appear to expand or contract when their circumference contours appear or disappear」

**輪郭の有無 → 位置** 種類 1、作者 1
種類: ポッゲンドルフ錯視(平行線をとる)〔弱〕
- 46691(opticalillusionnet)「the misalignment effect persists, weakly, in two objectively aligned segments even without the long parallel inducing lines」

**輪郭の有無 → 見える・消える** 種類 1、作者 1
種類: 縁を消すと円が消える
- 42057(anstis)「Adapting to the flickering contour leads to contour erasure, while adaptating to the surface does not」

**図と地 → 動きの有無** 種類 1、作者 1
種類: 万華鏡の動き(図と地のあいまいさ)〔弱〕
- 46255(ioty)「the other effects by ambiguous figure-ground segregation」

**個数 → 傾き** 種類 1、作者 1
種類: 文字列傾斜錯視(文字の数)〔弱〕
- 45032(arai)「5文字に比べ，6文字だとやや傾き感は少なくなりますが」

**個数 → 長さ・大きさ** 種類 1、作者 1
種類: オッペル・クント錯視
- 47471(benricho)「AとBの間には何本もの平行線を引き、BとCの間はそのままにします」

**個数 → 動きの有無** 種類 1、作者 1
種類: 歯車錯視(歯の数)
- 7005(visiome)「This illusion disappears when the number of cogs decreases」

**順番 → 明るさ** 種類 1、作者 1
種類: 明るく黄色いポスター・暗く青いポスター(明るさ)
- 20868(kitaoka)「both movies consist of the same frames (the order of presentation is different)」

**順番 → 色相** 種類 1、作者 1
種類: 明るく黄色いポスター・暗く青いポスター(色)
- 20868(kitaoka)「The left poster appears to be bright and yellowish while the right one appears to be dark and bluish」

**順番 → 動きの向き** 種類 1、作者 1
種類: 並べ順で走る向きが決まらない列車
- 16634(kitaoka)「aligned in the order of ADBEC to create an illusion in which the direction of travel is ambiguous」

**つながり・遮蔽 → 長さ・大きさ** 種類 1、作者 1
種類: 格子の向こうの人物
- 23163(kitaoka)「格子の向こうにいる人物は、左右の人物と同じ大きさであるが、小さく見える」

**つながり・遮蔽 → 位置** 種類 1、作者 1
種類: 遮蔽と速さ(Occlusion Velocity)
- 46250(ioty)「when one part of a moving object goes out of view before another part, the two pieces appear misaligned」

**形 → 傾き** 種類 1、作者 1
種類: 文字列傾斜錯視(字の形と並び)〔弱〕
- 45125(arai)「目だった水平線の列がなくとも，脳は傾いて見えると知覚することがある」

**形 → 長さ・大きさ** 種類 1、作者 1
種類: 三日月を消すと円が同じ大きさ(Eyes)
- 30971(kitaoka)「the blue crescents disappear and the circles appear to be the same in size」

**形 → 視線・顔の印象** 種類 1、作者 2
種類: 顔・目・鼻の形と視線
- 18608(kitaoka)「左右の顔は鼻の向きを除いて同一であるが」
- 18607(kitaoka)「視線方向はその奥行き手がかり示す方向に変わって見える」

**時間 → 位置** 種類 1、作者 1
種類: 反・重力レンズ錯視
- 6985(visiome)「When an adequate time shift is introduced between briefly presented inducer circles and target dots, the illusory displacement of target dots」

**時間 → 動きの有無** 種類 1、作者 1
種類: 提示時間と回転角
- 28236(kitaoka)「イメージの提示時間が長くなるにつれて、みかけの回転角度は小さくなる」

**時間 → 動きの向き** 種類 1、作者 0(ほかに作者不明 1)
種類: 一つの流れ・二つの流れ
- 747(commons)「at shorter alteration rates two continuous, and spatially, separate dots are seen」

**時間 → 輪郭の有無** 種類 1、作者 1
種類: はためく主観的輪郭(90度の位相差)
- 6925(visiome)「The subjective contour looks flattering when 90 degree phase difference is introduced」

**見る距離・細かさ → 色相** 種類 1、作者 1
種類: 見る距離・ぼけと口の赤み
- 18033(kitaoka)「the mouth appears to be reddish when observed at a distance or when it is blurred」

**見る距離・細かさ → 傾き** 種類 1、作者 1
種類: 見る距離で変わる文字列傾斜
- 45073(arai)「遠くから見たら傾いて見える文字列傾斜錯視、近くで見ると傾いて見える錯視」

**見る距離・細かさ → 奥行き・凹凸** 種類 1、作者 1
種類: 見る距離と色立体視
- 27946(kitaoka)「Chromostereopsis is strong when observers see the image at a distance」

**見る距離・細かさ → 形** 種類 1、作者 1
種類: 角張った円
- 22996(kitaoka)「遠くから見た方が効果が大きい」

**見る距離・細かさ → 視線・顔の印象** 種類 1、作者 0(ほかに作者不明 1)
種類: ハイブリッド画像
- 44747(ntt)「画面上で操作して画像を小さくするだけで笑顔はあらわれます」

## 4. 両方向か、片方だけか
同じ量どうし(明るさ→明るさ など)は除く。弱いものだけの向きには「弱」をつけた。

### 両方向 18組
| 組 | 行き | 帰り |
|---|---|---|
| 明るさ と 彩度 | 1 | 1 |
| 明るさ と 傾き | 1 | 2 |
| 明るさ と 曲がり | 2 | 1 |
| 明るさ と 位置 | 2 | 1弱 |
| 明るさ と 動きの有無 | 2 | 1 |
| 色相 と 傾き | 1 | 3 |
| 色相 と 長さ・大きさ | 1弱 | 2 |
| 色相 と 動きの有無 | 1 | 1弱 |
| 色相 と 速さ | 2 | 1 |
| 傾き と 長さ・大きさ | 5 | 1 |
| 傾き と 位置 | 1弱 | 1 |
| 傾き と 奥行き・凹凸 | 2 | 1 |
| 傾き と 形 | 1 | 1弱 |
| 長さ・大きさ と 動きの有無 | 2 | 1 |
| 位置 と 動きの有無 | 1 | 1弱 |
| 位置 と 動きの向き | 1 | 1 |
| 位置 と 奥行き・凹凸 | 1 | 1 |
| 動きの有無 と 奥行き・凹凸 | 1 | 1 |

### 片方だけ 60組
| 見つかった向き | 種類 | 逆向き |
|---|---|---|
| 色相 → 明るさ | 2 | 見つからない |
| 明るさ → 長さ・大きさ | 3 | 見つからない |
| 明るさ → 間隔 | 1 | 見つからない |
| 明るさ → 動きの向き | 3 | 見つからない |
| 明るさ → 速さ | 2 | 見つからない |
| 明るさ → 奥行き・凹凸 | 3 | 記憶では、ある |
| 輪郭の有無 → 明るさ | 2 | 記憶では、ある |
| 明るさ → 見える・消える | 2 | 見つからない |
| 順番 → 明るさ | 1 | 見つからない |
| 明るさ → つながり・遮蔽 | 1 | 見つからない |
| 明るさ → 形 | 1 | 見つからない |
| 明るさ → 視線・顔の印象 | 2 | 見つからない |
| 彩度 → 色相 | 1 | 見つからない |
| 間隔 → 色相 | 1 | 見つからない |
| 動きの向き → 色相 | 1弱 | 見つからない |
| 色相 → 奥行き・凹凸 | 2 | 記憶では、ある |
| 色相 → 見える・消える | 1 | 見つからない |
| 順番 → 色相 | 1 | 見つからない |
| 色相 → 時間 | 1 | 見つからない |
| 見る距離・細かさ → 色相 | 1 | 見つからない |
| 位置 → 彩度 | 1 | 見つからない |
| 傾き → 曲がり | 1 | 見つからない |
| 傾き → 動きの有無 | 1 | 見つからない |
| 傾き → 動きの向き | 1 | 見つからない |
| 傾き → 輪郭の有無 | 1 | 見つからない |
| 傾き → 見える・消える | 1弱 | 見つからない |
| 個数 → 傾き | 1弱 | 見つからない |
| 傾き → 視線・顔の印象 | 3 | 見つからない |
| 見る距離・細かさ → 傾き | 1 | 見つからない |
| 曲がり → 長さ・大きさ | 1弱 | 見つからない |
| 動きの有無 → 曲がり | 1 | 見つからない |
| 位置 → 長さ・大きさ | 4 | 見つからない |
| 奥行き・凹凸 → 長さ・大きさ | 3 | 記憶では、ある |
| 輪郭の有無 → 長さ・大きさ | 1 | 見つからない |
| 個数 → 長さ・大きさ | 1 | 記憶では、ある |
| つながり・遮蔽 → 長さ・大きさ | 1 | 見つからない |
| 形 → 長さ・大きさ | 1 | 見つからない |
| 長さ・大きさ → 視線・顔の印象 | 1 | 見つからない |
| 位置 → 間隔 | 1 | 見つからない |
| 間隔 → 奥行き・凹凸 | 2 | 見つからない |
| 輪郭の有無 → 位置 | 1弱 | 見つからない |
| つながり・遮蔽 → 位置 | 1 | 見つからない |
| 時間 → 位置 | 1 | 見つからない |
| 位置 → 視線・顔の印象 | 2 | 見つからない |
| 動きの有無 → 速さ | 1弱 | 見つからない |
| 動きの有無 → 見える・消える | 1 | 見つからない |
| 図と地 → 動きの有無 | 1弱 | 見つからない |
| 個数 → 動きの有無 | 1 | 見つからない |
| 時間 → 動きの有無 | 1 | 見つからない |
| 動きの向き → 速さ | 1 | 見つからない |
| 動きの向き → 奥行き・凹凸 | 1 | 記憶では、ある |
| 順番 → 動きの向き | 1 | 見つからない |
| 時間 → 動きの向き | 1 | 見つからない |
| 速さ → つながり・遮蔽 | 1 | 見つからない |
| 見る距離・細かさ → 奥行き・凹凸 | 1 | 見つからない |
| 輪郭の有無 → 見える・消える | 1 | 見つからない |
| 時間 → 輪郭の有無 | 1 | 見つからない |
| 形 → 視線・顔の印象 | 1 | 見つからない |
| 見る距離・細かさ → 形 | 1 | 見つからない |
| 見る距離・細かさ → 視線・顔の印象 | 1 | 見つからない |

### 同じ量どうし
見つかった: 明るさ、色相、彩度、傾き、長さ・大きさ、動きの有無、動きの向き。
見つからない: 曲がり(記憶では、ある)、間隔、位置(記憶では、ある)、速さ(記憶では、ある)、奥行き・凹凸(記憶では、ある)、輪郭の有無(記憶では、ある)、見える・消える、図と地、個数(記憶では、ある)、順番、つながり・遮蔽、形(記憶では、ある)、時間、視線・顔の印象、見る距離・細かさ。

## 5. どこにも出てこない欄
欄は 22×22 = 484。見つかった欄 103、空いた欄 381(うち記憶で補えるもの 35)。
「*」は、記憶で補えるもの(下の6)。

- **明るさ →** 色相、輪郭の有無*、図と地*、個数、順番、時間*、見る距離・細かさ
- **色相 →** 彩度、曲がり、間隔、位置、動きの向き、輪郭の有無、図と地、個数、順番、つながり・遮蔽*、形、視線・顔の印象、見る距離・細かさ
- **彩度 →** 傾き、曲がり、長さ・大きさ、間隔、位置、動きの有無、動きの向き、速さ、奥行き・凹凸、輪郭の有無、見える・消える、図と地、個数、順番、つながり・遮蔽、形、時間、視線・顔の印象、見る距離・細かさ
- **傾き →** 彩度、間隔、速さ、図と地*、個数、順番、つながり・遮蔽、時間、見る距離・細かさ
- **曲がり →** 色相、彩度、傾き、曲がり*、間隔、位置、動きの有無、動きの向き、速さ、奥行き・凹凸、輪郭の有無、見える・消える、図と地*、個数、順番、つながり・遮蔽、形、時間、視線・顔の印象、見る距離・細かさ
- **長さ・大きさ →** 明るさ、彩度、曲がり、間隔、位置、動きの向き、速さ*、奥行き・凹凸*、輪郭の有無、見える・消える、図と地*、個数*、順番、つながり・遮蔽、形、時間*、見る距離・細かさ
- **間隔 →** 明るさ、彩度、傾き、曲がり、長さ・大きさ、間隔、位置、動きの有無、動きの向き、速さ、輪郭の有無、見える・消える、図と地、個数*、順番、つながり・遮蔽*、形、時間*、視線・顔の印象、見る距離・細かさ
- **位置 →** 色相、曲がり、位置*、速さ、輪郭の有無、見える・消える、図と地、個数、順番*、つながり・遮蔽、形、時間、見る距離・細かさ
- **動きの有無 →** 彩度、傾き、間隔、動きの向き、輪郭の有無、図と地、個数、順番、つながり・遮蔽、形、時間、視線・顔の印象、見る距離・細かさ
- **動きの向き →** 明るさ、彩度、傾き、曲がり、長さ・大きさ、間隔、動きの有無、輪郭の有無、見える・消える、図と地、個数、順番、つながり・遮蔽*、形、時間、視線・顔の印象、見る距離・細かさ
- **速さ →** 明るさ、彩度、傾き、曲がり、長さ・大きさ*、間隔、位置、動きの有無、動きの向き、速さ*、奥行き・凹凸、輪郭の有無、見える・消える、図と地、個数、順番、形、時間*、視線・顔の印象、見る距離・細かさ
- **奥行き・凹凸 →** 明るさ*、色相*、彩度、曲がり、間隔、動きの向き*、速さ、奥行き・凹凸*、輪郭の有無、見える・消える、図と地、個数、順番、つながり・遮蔽*、形、時間、視線・顔の印象、見る距離・細かさ
- **輪郭の有無 →** 色相*、彩度、傾き、曲がり、間隔、動きの有無、動きの向き、速さ、奥行き・凹凸、輪郭の有無*、図と地、個数、順番、つながり・遮蔽、形、時間、視線・顔の印象、見る距離・細かさ
- **見える・消える →** 明るさ、色相、彩度、傾き、曲がり、長さ・大きさ、間隔、位置、動きの有無、動きの向き、速さ、奥行き・凹凸、輪郭の有無、見える・消える、図と地、個数、順番、つながり・遮蔽、形、時間、視線・顔の印象、見る距離・細かさ
- **図と地 →** 明るさ、色相、彩度、傾き、曲がり、長さ・大きさ、間隔、位置、動きの向き、速さ、奥行き・凹凸、輪郭の有無、見える・消える、図と地、個数、順番、つながり・遮蔽、形、時間、視線・顔の印象、見る距離・細かさ
- **個数 →** 明るさ、色相、彩度、曲がり、間隔、位置、動きの向き、速さ、奥行き・凹凸、輪郭の有無、見える・消える、図と地、個数*、順番、つながり・遮蔽、形、時間*、視線・顔の印象、見る距離・細かさ
- **順番 →** 彩度、傾き、曲がり、長さ・大きさ、間隔、位置、動きの有無、速さ、奥行き・凹凸、輪郭の有無、見える・消える、図と地、個数、順番、つながり・遮蔽、形、時間*、視線・顔の印象、見る距離・細かさ
- **つながり・遮蔽 →** 明るさ、色相、彩度、傾き、曲がり、間隔、動きの有無、動きの向き、速さ、奥行き・凹凸、輪郭の有無、見える・消える、図と地、個数*、順番、つながり・遮蔽、形、時間、視線・顔の印象、見る距離・細かさ
- **形 →** 明るさ、色相、彩度、曲がり、間隔、位置、動きの有無、動きの向き、速さ、奥行き・凹凸、輪郭の有無、見える・消える、図と地、個数、順番、つながり・遮蔽、形*、時間、見る距離・細かさ
- **時間 →** 明るさ*、色相、彩度、傾き、曲がり、長さ・大きさ*、間隔、速さ、奥行き・凹凸、見える・消える、図と地、個数、順番、つながり・遮蔽、形、時間、視線・顔の印象、見る距離・細かさ
- **視線・顔の印象 →** 明るさ、色相、彩度、傾き、曲がり、長さ・大きさ、間隔、位置、動きの有無、動きの向き、速さ、奥行き・凹凸、輪郭の有無、見える・消える、図と地、個数、順番、つながり・遮蔽、形、時間、視線・顔の印象、見る距離・細かさ
- **見る距離・細かさ →** 明るさ、彩度、曲がり、長さ・大きさ、間隔、位置、動きの有無、動きの向き、速さ、輪郭の有無、見える・消える、図と地、個数、順番、つながり・遮蔽、時間、見る距離・細かさ

Bとして一度も認められなかった量: 図と地、個数、順番、見る距離・細かさ。
Aとして一度も認められなかった量: 見える・消える、視線・顔の印象。

## 6. 記憶で補ったもの(束にはない)
**私の記憶だけで、文献で確かめていない。** 数には入れていない。

| A → B | 名前 |
|---|---|
| 曲がり → 曲がり | 曲がりの残効(Gibson) |
| 形 → 形 | 形の残効・形の対比(Suzuki・Cavanagh) |
| 個数 → 個数 | 数の残効(Burr・Ross) |
| 長さ・大きさ → 個数 | 点の大きさ・広さで数が変わる |
| 間隔 → 個数 | 点の密度・まとまりで数が変わる |
| つながり・遮蔽 → 個数 | 点を線でつなぐと少なく見える |
| 速さ → 速さ | 速さの残効 |
| 速さ → 時間 | 動くものは長く続いて見える |
| 速さ → 長さ・大きさ | 動く物の縮み |
| 長さ・大きさ → 速さ | 大きいものは遅く見える(Brown) |
| 長さ・大きさ → 時間 | 大きいものは長く見える |
| 明るさ → 時間 | 明るいものは長く見える |
| 個数 → 時間 | 数が多いと長く見える |
| 順番 → 時間 | まれなもの・最初のものは長く見える(oddball) |
| 時間 → 長さ・大きさ | タウ効果(時間の間が空間の間隔を変える)。間隔の欄にも入る |
| 間隔 → 時間 | カッパ効果 |
| 時間 → 明るさ | ブロッカ-ズルツァー効果 |
| 奥行き・凹凸 → 明るさ | マッハのカード、Gilchristの奥行きと明るさ |
| 奥行き・凹凸 → 色相 | 色つきマッハカード(Bloj・Kersten・Hurlbert) |
| 奥行き・凹凸 → つながり・遮蔽 | 手前の遮蔽物があると切れ端がつながる |
| 奥行き・凹凸 → 奥行き・凹凸 | 奥行き対比・奥行きの残効 |
| 長さ・大きさ → 奥行き・凹凸 | 大きいものは近く見える |
| 位置 → 順番 | 注意を向けた側が先に見える(prior entry) |
| 位置 → 位置 | 重力レンズ錯視(名前は束にも出るが、円の位置を変えた記述はない) |
| 輪郭の有無 → 輪郭の有無 | 輪郭どうしのマスキング |
| 輪郭の有無 → 色相 | 水彩錯視は縁が要る |
| 明るさ → 輪郭の有無 | 等輝度では主観的輪郭が弱い |
| 明るさ → 図と地 | 暗い方・コントラストの高い方が図になりやすい |
| 長さ・大きさ → 図と地 | 小さい領域が図になりやすい |
| 曲がり → 図と地 | 凸の領域が図になりやすい |
| 傾き → 図と地 | 水平・垂直の領域が図になりやすい |
| 動きの向き → つながり・遮蔽 | 共通運命 |
| 色相 → つながり・遮蔽 | 似た色のまとまり |
| 間隔 → つながり・遮蔽 | 近いものはまとまる |
| 奥行き・凹凸 → 動きの向き | 床屋のポールの奥行き(Shimojo ら) |

## 7. A不明としたもの(代表)
見えは狂うが、何を変えると変わるのかが、記述から分からない。すべてではない。

| 種類 | B | 理由 | 原文 |
|---|---|---|---|
| 止まった図が動く錯視の多く(四色の並び・中心ドリフト) | 動きの有無 | 明るさ・色・形が一緒に並び、何を変えると止まるかが書かれていない | 28936「周辺視では、円盤は時計回りに回転して見える」 |
| ポッゲンドルフ錯視(元の図) | 位置 | 見えだけが書かれている | 6833「The two oblique line segments are aligned but the upper one appears to shift upward」 |
| 動きによる消失(MIB) | 見える・消える | 動きを止めた時の見えが書かれていない | 51547「the three yellow dots in this image disappear when fixating」 |
| ふるえるハート | 動きの有無 | 色を変えた図が並ぶが、比べた記述がない | 16339「Hearts appear to move when the image is moved or your pair of glasses are moved」 |
| ピンナ錯視・傾いた線の回転 | 動きの向き | 要素の傾きを変えた時の記述がない | 44795「自分の顔を近づけたり遠ざけたりしてください」 |
| サイコロ羊羹(奥ほど明るい) | 明るさ | 奥行きと周りの明るさが一緒に変わる | 23026「同じ輝度であるが、奥にいくほど明るく見える」 |
| 2+2=5(Winston Smith) | 個数 | 何を変えたかがこの記述だけでは分からない | 45947「But is 2+2=4 always true?」 |
| ヘルマン格子・きらめき格子 | 明るさ | 元の図は明るさ・見る位置・形が分けられない | 33212「If you keep your eyes directly on a single intersection however, the dark dot does not appear」 |
| ザンダー錯視 | 長さ・大きさ | 平行四辺形の傾き・大きさ・奥行きが分けられない | 44983「実際は AX の長さと AY の長さは同じです」 |
| 水玉でふくらむ市松 | 曲がり | 点の位置か明るさか分からない | 51092「seem to curve into a sphere because of the white dots」 |
| 遮蔽錯視の楕円の色 | 色相 | 遮蔽と前の色が一緒に変わる | 45886「the ovals are identical, but the left appears red and the right appears blue」 |
| 薄氷静止錯視など重なる格子の動き | 動きの有無 | 動き・奥行き・密度が一緒に入る | 24810「それらは左に動く背景の手前に薄い氷の膜のように浮いて見える」 |
| マッハの帯 | 明るさ | 比べる図の記述がない | 50737「the left-hand edge of each band looks darker than it actually is」 |
| ベンハムのコマ型(白黒の絵の切りかえで色が見える) | 色相 | 明るさの並びか、出る順番か、速さか分からない | 20872「物理的にはグレースケールの絵3枚でできている」 |
| シュブルール錯視(上下反転) | 明るさ | 向きか並び順か分からない | 42284「set B is simply inverted」 |

## 8. 数えにくかった所
1. **「位置」と「明るさ」**。カフェウォールは升の位置、曲がり盲は明暗の位置が原因とも書ける。図の中で動かした物と、動かした結果の明るさの並びとが分けられない。曲がり盲は明るさ、カフェウォールは位置に入れた。
2. **「傾き」に図全体の向きを入れたこと**。さかさま顔、クレーター、棚の影は、線の傾きではなく図の上下。分けると、傾き→明るさ、傾き→奥行き、傾き→顔の印象の多くは「図の向き」の欄に移る。
3. **「位置」に見る場所を入れたこと**。位置→彩度、位置→動きの有無、位置→動きの向きは、周辺視の記述だけ。
4. **比べる図があっても、一つの量だけとは限らない**。光滲は、図と背景の明るさが両方逆になる。ミュラー・リヤーは、矢羽の傾きと、全体の広がりが一緒に変わる。
5. **奥行きの A は、描いた奥行きか、見えた奥行きか**。両眼立体視とシュレーダーの階段は「見えた奥行き」。廊下や月の絵は「描いた手がかり」。同じ欄に入れた。
6. **間隔・大きさ・密度・個数**。縞の幅を変えると、四つとも変わる。オッペル・クントは個数、市松の帯は間隔に入れたが、入れかえられる。
7. **色相の A は、明るさがまざっていることが多い**。等輝度と書かれたものは、画面の規格の上での値で、見る人に合わせていない。
8. **同じ画面を小さくすることと、離れて見ること**。大きさと見る距離のどちらにも入る(並置混色、視線、ハイブリッド画像)。
9. **止まった図が動く錯視**は、束の中でとても多い(数えていない)が、ほとんどが A不明。明るさの順が原因という説は広く知られているが、束の記述にある「変えたら変わった」は、暗い所で逆に回る、小さいと弱い、など少しだけだった。
10. 作者の数は、北岡さんのページが束の約半分をしめるので、かたよっている。
11. **明るさ→色相は空いたが、近いものはある**。白黒の絵の切りかえで色が見える図(ベンハムのコマ型)は、順番・時間・速さと分けられず、A不明にした。速さを変えた記述があるものだけ、速さ→色相に入れた。
12. **決まりの上で空く欄がある**。「見る距離・細かさ」は B に、「見える・消える」「視線・顔の印象」は A にしにくい量なので、その列と行が空くのは束のせいではない。
13. だまし絵、写真、体や手の錯覚、音の錯覚、反転図形だけの図は、数えていない。
