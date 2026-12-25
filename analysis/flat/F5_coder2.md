# FLAT5 二人目の数え(coder2)

原因の量 A を変えると、別の量 B の見えが狂う。その組を記述から数えました。解釈は書いていません。
もう一人の結果は見ていません。ただし、数える前に FLAT5.md の「最初の印象」を読んでいます。その分、まっさらな目ではありません。

- 札と計算: `analysis/flat/f5_coder2.py`(札は手で付けたもの)
- 種類ごとの一覧: `data/analysis/flat5/coder2.csv`(全番号、画像の番号、引用つき)
- 番号は illusions.db の items の番号です。

## 読んだ範囲

- 選び方は f5_text.py と同じで、作者の上限なし、4,879件。
- AI に入れない約束の作品(バッハ氏)55件を外し、残り **4,824件**。
- 文の始めが同じもの307件と、「回って見える」「傾いて見える」「同じ色」だけの短い北岡氏の文562件は、機械でまとめました。残りは3,955件です。
- 残りのうち、小さい所の分はほぼ全部読みました。各記述は、見えの語がある文の初めの120〜230字です。
- 北岡氏の分は、同じ型の文を機械で省きながら読みました。
- moillusions の1,259件は、量の語が2つ以上ある244件を読み、あとの1,015件は「同じ大きさ」などの語で拾った27か所だけ見ました。**ここが一番うすい所です。**
- 全文から「〜による」「弱くなる」「消える時」などの言葉を機械で探し、78か所を読んで、抜けていた組を4つ足しました。
- 束の件数は増やしていません。必要なら全文に戻って確かめました(100件あまり)。画像は見ていません。

## 結果のまとめ

- 種類は **202**。このうち A を認めたのは **176**、「A不明」は **26**。
- 量どうしの組は171通り(下の19の量)。両方の向きがあるのは **14**、片方だけは **41**、どちらもないのは **116**。
- 1種類、1作者だけの欄がたくさんあります。「両方ある」の多くは、逆向きが1種類だけです。

## 表1 A(行)→B(列)

数字は種類の数、かっこは独立な作者の数です。空欄は「この束の記述からは見つからなかった」という意味で、「起きない」ではありません。
下の7行は、図の量ではなく見る条件です。「A不明」の行は、狂う量だけ分かるものです。

|A＼B|明るさ|色相|彩度|傾き|曲がり|長さ・大きさ|間隔|位置|動きの有無|動きの向き|速さ|奥行き・凹凸|輪郭の有無|図と地|個数|順番|つながり|形|時間|見えの有無|表情・視線|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|明るさ|5(8)|1(1)|1(1)|2(2)|1(1)|1(2)|1(1)|1(1)|2(2)|6(3)|1(2)|4(1)|1(4)||||2(2)|1(4)||1(1)|2(1)|
|色相|1(1)|7(9)||||1(1)||||1(1)|1(1)|1(3)||||||||||
|彩度|1(1)||1(1)|||||||||||||||||||
|傾き|1(1)|1(1)||4(6)|2(5)|4(9)||||||1(1)||||||1(3)|||1(1)|
|曲がり|1(1)||||1(1)|||||||||||||||||
|長さ・大きさ||||||5(6)||||||1(1)|||||||||1(1)|
|間隔||1(1)||||||1(1)||1(1)||2(2)||||1(1)||||||
|位置||||1(2)||4(6)|1(1)|1(1)||||1(2)|||||||||1(1)|
|動きの有無|1(1)||||1(1)|||1(2)||||1(1)||||||||1(2)||
|動きの向き||||||||1(1)||3(5)|1(1)|1(1)||||||1(1)||||
|速さ||1(1)|||||||||||||||1(1)|||||
|奥行き・凹凸||||3(1)||3(4)||1(1)|1(1)|1(2)||1(1)|1(1)||||||||1(1)|
|輪郭の有無|1(1)|1(2)||||1(1)||||||||||||||||
|図と地|2(1)|||||||1(1)|||1(1)|||||||||||
|個数||||1(1)||1(1)|||1(1)|||||||||||||
|順番||||1(1)||||||||||||||||||
|つながり|2(2)|||||1(1)||||||||||||||||
|形||||||||||||2(1)|||||||||1(1)|
|時間||||||||1(1)|1(1)||||||||1(1)|||||
|画像の向き|1(1)|||||1(2)||||||1(3)||||||2(5)|||2(3)|
|視野の場所|1(1)|1(1)|1(1)|||1(1)|||1(2)|1(1)||||||||2(3)||1(1)||
|ぼけ・見る距離|1(1)|1(1)||1(1)|||||1(1)||1(1)|1(1)||||||1(4)|||1(3)|
|見る人の動き|1(1)|1(1)||||1(1)|||1(2)|2(3)|2(2)|||||||||||
|順応|2(1)|1(4)||||1(1)||||1(2)|||||||1(1)|||1(3)||
|注意|1(1)|1(1)||||||1(1)||||||||1(1)||||||
|めがね(光学)||||1(1)||||||||||||||||||
|A不明|2(9)|1(2)||1(3)|2(2)|2(4)|2(1)|2(5)|3(4)|1(1)||2(6)|1(5)|1(2)|1(1)||2(5)|1(1)||1(2)|1(1)|

## 表2 両方の向きか、片方だけか

数字は種類の数(左→右 / 右→左)です。

**両方**: 明るさ⇄色相(1/1)、明るさ⇄彩度(1/1)、明るさ⇄傾き(2/1)、明るさ⇄曲がり(1/1)、明るさ⇄動きの有無(2/1)、明るさ⇄輪郭の有無(1/1)、明るさ⇄つながり(2/2)、色相⇄速さ(1/1)、傾き⇄奥行き・凹凸(1/3)、長さ・大きさ⇄奥行き・凹凸(1/3)、間隔⇄位置(1/1)、位置⇄奥行き・凹凸(1/1)、動きの有無⇄奥行き・凹凸(1/1)、動きの向き⇄奥行き・凹凸(1/1)

**片方だけ**: 明るさ→長さ・大きさ(1)、明るさ→間隔(1)、明るさ→位置(1)、明るさ→動きの向き(6)、明るさ→速さ(1)、明るさ→奥行き・凹凸(4)、図と地→明るさ(2)、明るさ→形(1)、傾き→色相(1)、色相→長さ・大きさ(1)、間隔→色相(1)、色相→動きの向き(1)、色相→奥行き・凹凸(1)、輪郭の有無→色相(1)、傾き→曲がり(2)、傾き→長さ・大きさ(4)、位置→傾き(1)、個数→傾き(1)、順番→傾き(1)、傾き→形(1)、動きの有無→曲がり(1)、位置→長さ・大きさ(4)、輪郭の有無→長さ・大きさ(1)、個数→長さ・大きさ(1)、つながり→長さ・大きさ(1)、間隔→動きの向き(1)、間隔→奥行き・凹凸(2)、間隔→順番(1)、動きの有無→位置(1)、動きの向き→位置(1)、図と地→位置(1)、時間→位置(1)、個数→動きの有無(1)、時間→動きの有無(1)、動きの向き→速さ(1)、動きの向き→形(1)、図と地→速さ(1)、速さ→つながり(1)、奥行き・凹凸→輪郭の有無(1)、形→奥行き・凹凸(2)、時間→つながり(1)

**どちらもない**: 明るさ・個数、明るさ・順番、明るさ・時間、色相・彩度、色相・曲がり、色相・位置、色相・動きの有無、色相・図と地、色相・個数、色相・順番、色相・つながり、色相・形、色相・時間、彩度・傾き、彩度・曲がり、彩度・長さ・大きさ、彩度・間隔、彩度・位置、彩度・動きの有無、彩度・動きの向き、彩度・速さ、彩度・奥行き・凹凸、彩度・輪郭の有無、彩度・図と地、彩度・個数、彩度・順番、彩度・つながり、彩度・形、彩度・時間、傾き・間隔、傾き・動きの有無、傾き・動きの向き、傾き・速さ、傾き・輪郭の有無、傾き・図と地、傾き・つながり、傾き・時間、曲がり・長さ・大きさ、曲がり・間隔、曲がり・位置、曲がり・動きの向き、曲がり・速さ、曲がり・奥行き・凹凸、曲がり・輪郭の有無、曲がり・図と地、曲がり・個数、曲がり・順番、曲がり・つながり、曲がり・形、曲がり・時間、長さ・大きさ・間隔、長さ・大きさ・動きの有無、長さ・大きさ・動きの向き、長さ・大きさ・速さ、長さ・大きさ・図と地、長さ・大きさ・順番、長さ・大きさ・形、長さ・大きさ・時間、間隔・動きの有無、間隔・速さ、間隔・輪郭の有無、間隔・図と地、間隔・個数、間隔・つながり、間隔・形、間隔・時間、位置・速さ、位置・輪郭の有無、位置・個数、位置・順番、位置・つながり、位置・形、動きの有無・動きの向き、動きの有無・速さ、動きの有無・輪郭の有無、動きの有無・図と地、動きの有無・順番、動きの有無・つながり、動きの有無・形、動きの向き・輪郭の有無、動きの向き・図と地、動きの向き・個数、動きの向き・順番、動きの向き・つながり、動きの向き・時間、速さ・奥行き・凹凸、速さ・輪郭の有無、速さ・個数、速さ・順番、速さ・形、速さ・時間、奥行き・凹凸・図と地、奥行き・凹凸・個数、奥行き・凹凸・順番、奥行き・凹凸・つながり、奥行き・凹凸・時間、輪郭の有無・図と地、輪郭の有無・個数、輪郭の有無・順番、輪郭の有無・つながり、輪郭の有無・形、輪郭の有無・時間、図と地・個数、図と地・順番、図と地・つながり、図と地・形、図と地・時間、個数・順番、個数・つながり、個数・形、個数・時間、順番・つながり、順番・形、順番・時間、つながり・形、形・時間

**Bとして一度も出ない量**: 時間。図と地と個数は、A不明の記述だけです。
**Aとして一度も出ない量**: なし。彩度、曲がり、速さ、輪郭の有無、図と地、個数、順番、つながり、形、時間は、A としての種類が3つ以下です。

## 表3 空いている欄のうち、名のよく知られた錯視があるもの(記憶)

ここは**私の記憶**です。束からではなく、文献でも確かめていません。表1と表2には数えていません。

|欄|錯視|
|---|---|
|時間→明るさ|短い光は、長さによって明るさが変わる(ブロッホ、ブロカ・ズルツァー)|
|速さ→明るさ|回る白黒の円盤が灰色に見える(タルボット・プラトー)|
|奥行き・凹凸→明るさ|マッハの折れ紙、ギルクリスト(1977)。この束に入っていない(似た言及も原因の形では見つからない)|
|奥行き・凹凸→色相|色つきの折れ紙(ブロイら 1999)|
|傾き→動きの向き|窓ごしの縞(床屋の看板)。束には回る床屋の柱の絵(20796)があるが、原因の記述がない|
|長さ・大きさ→動きの向き|窓の縦横の長さで縞の流れる向きが変わる(床屋の看板)|
|長さ・大きさ→速さ|大きい物は遅く見える(ブラウン 1931)|
|速さ→奥行き・凹凸|運動視差。遅い側が遠く見える|
|速さ→位置|動く物の消えた所が先にずれる(表象的慣性、フレーリッヒ効果)|
|動きの有無→長さ・大きさ|動くエビングハウス(ムルチェックら 2015)|
|間隔→時間、時間→間隔|カッパ効果、タウ効果|
|速さ→時間、長さ・大きさ→時間、個数→時間|速い、大きい、多いほど長く感じる|
|順番→時間|くり返しの中の変わり者は長く感じる(オドボール)|
|間隔→つながり|近い物どうしがまとまる(近接)|
|色相→つながり、明るさ→つながり|似た物どうしがまとまる(類同)|
|動きの向き→つながり|同じ向きに動く物がまとまる(共通運命)|
|傾き→つながり|向きのそろった線分が1本につながる(フィールドら 1993)|
|つながり→動きの向き|角を隠すとひし形の動きがばらける(ロランソーとシフラー 1992)|
|長さ・大きさ→図と地、形→図と地|狭い方、出っぱった方が図になりやすい(ルビン、カニッツァ)|
|位置→個数、つながり→個数|そろえて並べると多く、線でつなぐと少なく見える|
|順応→傾き、順応→曲がり、順応→個数|傾き残効、曲がり残効(ギブソン)、数の残効(バーとロス 2008)|

## 表4 欄ごとの中身(A を認めたもの)

*印は、色を変えた対で、明るさも一緒に変わっているらしいものです。引用は原文のままで、長いものは「…」で切りました。

|A→B|種類|作者|種類の名前|代表の番号と原文|
|---|---|---|---|---|
|明るさ→明るさ|5|8|明るさの対比(まわりの明るさ)・縁だけの明るさの段(クレイク・オブライエン型)・図を重ね物に見せる雲もよう(アンダーソン型)・ホワイト錯視(灰色)・細い線による明るさの同化|6822「A gray area surrounded by a darker background appears to be brighter (lighter) than it is, while a g…」<br>42060「The left and right regions have the same luminance but the spur-shaped luminance profile makes the r…」|
|明るさ→色相|1|1|白黒の並ぶ向きで黄・青に見える|30236「見え方 （左） 黒→ターゲット→白→黒 ・・・ 黄みがかって見える。」|
|明るさ→彩度|1|1|明るいほど色が濃く見える(ハント効果)|532「The four horizontal bands contain exactly the same colours (hue and saturation), yet the brighter ba…」|
|明るさ→傾き|2|2|カフェウォール(目地の明るさで消える・逆になる)・ミュンスターベルク(白黒を反転すると逆に傾く)|45118「一方，水平線が黒いタイルより黒い場合が図6左で，この場合，ねじれ紐状のパターンは明らかに現れません．」<br>44975「） ところで、ミュンスターベルク錯視はパターンを反転すると水平線が右下がりに見えるので、空港のデザインの基本パターンを反転すれば」|
|明るさ→曲がり|1|1|佐々木の彎曲(黒い円は外、灰色の円は内)|16592「「佐々木の彎曲錯視」 白いダイヤモンド型は正方形を45度傾けた図形であるが、左の図では、黒い円と接するところを頂点として外向きに曲がって見える。」|
|明るさ→長さ・大きさ|1|2|光滲(白は黒より大きい)|24965「光滲現象 irradiation 白の正方形が黒の正方形よりも大きく見える。」<br>1769「If we look at the figure, the white square in the black field appears to be larger than the black sq…」|
|明るさ→間隔|1|1|背景が白いと、しるしの間が長い(ねじれひもの絵)|13741「「フレーザー錯視のダイヤモンドの距離錯視」 右半分の背景白の図の左端の黒ダイヤモンドから右端の黒ダイヤモンドまでの距離は、左半分の背景灰色の図の同距離と同じなのですが、右半分の方が長く見える。」|
|明るさ→位置|1|1|背景の明るさを揺らすと物がはねる|46260「The perceived location of the separation between light and dark regions changes as the background is…」|
|明るさ→動きの有無|2|2|明るさの坂を消すと低い方から動く・白黒の縁取りをすると回る|46248「This motion lasts ~700ms, as if the stimulus moves from the low to the high luminance contrast side.」<br>19346「）に黒と白の縁取りをするとリングが回転して見える（左上・右上・中下は反時計回り、残り3つは時計回り）。」|
|明るさ→動きの向き|6|3|蛇の回転(明暗の並ぶ向き)・蛇の回転の色つき(暗い所で逆)・反転ファイ・点の明るさの差で跳ぶ向きが変わる・赤が緑より明るいと右へ跳ぶ・明るさが変わる瞬間に外へ・内へ動く|10826「輝度グラデーションの中で暗→明の方向に動いて見える図形の例 左のリングは時計回りに回転して見え、右のリングは反時計回りに回転して見える。」<br>22597「印刷物を暗い所で見ると、その逆方向に動いて見える。」|
|明るさ→速さ|1|2|フットステップ錯視(縞との明るさの差)|16524「The rectangles appear to speed up when their edges pass over pinstripes.」<br>23522「「消える錯視のパターンを用いたフットステップ錯視」 赤い正方形は等速で左右に動いているが、速度が速くなったり遅くなったりするように見える。」|
|明るさ→奥行き・凹凸|4|1|明暗の坂の向きで凹凸・明るい所が手前・片目を暗くすると奥行きが出る(プルフリッヒ)・色立体視(背景が白いと消える)|15736「Squares (a) appear to be convex whereas squares (b) to be concave, though the luminance gradient of …」<br>15734「"Coil springs" Bright regions appear to be in front and dark ones behind.」|
|明るさ→輪郭の有無|1|4|マッハの帯(明るさの折れ目に線)|6848「Illusory dark or light lines are observed at the borders between homogeneous luminance fields and lu…」<br>1269「Notice that dark and light bands appear on either side of the short gradient.」|
|明るさ→つながり|2|2|視覚的ファントム(遮る物の明るさで続く所が変わる)・重なりの明るさで8の字か2つの輪か|6827「When a dark-to-light luminance grating is occluded by a bright (light) occluder, the bright (light) …」<br>46181「Even without any spots, if the brightness of the intersections where the rings overlap makes the rin…」|
|明るさ→形|1|4|曲がり盲(明暗の置き方で波が角ばる)|12301「「曲がり盲」 すべて同じサイン波であるが、明の部分と暗の部分の位置によって形が異なって見える。」<br>31503「Gently curved lines appear angular, creating the illusion of a zigzag line.」|
|明るさ→見えの有無|1|1|明るさの差が小さい縁は消える|16555「An extinction effect of edges of low contrast.」<br>46470「The upper-right blue and the lower-left yellow rectangles appear to be indistinct or sometimes appea…」|
|明るさ→表情・視線|2|1|白黒を反転すると視線が逆・白目の片側を暗くすると視線がずれる|18602「「モナリザのボガート錯視」 モナリザの目をネガポジ反転させると、オリジナルとは反対の方向を見ているように見える。」<br>27647「白目の部分を暗くすると、暗くした方向に視線がずれて見える。」|
|色相→明るさ|1|1|暖色は同じ輝度でも明るく見える|147「The Helmholtz–Kohlrausch effect: "warm" colours like red and violet have higher perceived luminance …」|
|色相→色相|7|9|ムンカー錯視・色の対比・色の同化・水彩錯視(縁の色)・コンフェッティ錯視(4〜10色)・色のフィルターと色の恒常性・ネオン色拡散(欠けた所に色線を足す)|10161「The left heart appears to be magenta while the right one appears to be orange, though they are the s…」<br>6835「When a small patch is surrounded by a color field, the patch appears to be tinted in the opponent co…」|
|色相→長さ・大きさ|1|1|黄に見える列は青に見える列より幅が広い*|23727「「クレイク・オブライエン・コーンスイート効果の刺激におけるコラム幅の錯視」 黄色く見えるコラムは青く見えるコラムよりも幅が広く見えるが、それらの幅は実は等しい。」|
|色相→動きの向き|1|1|背景の色で回る向きが逆*|23111「「ウミヘビの回転の逆転」 左右のウミヘビは全く同じであるが、黄緑を背景にした左半分では反時計回りに、紫を背景にした右半分では時計回りに回転して見える。」|
|色相→速さ|1|1|赤青の縞は白黒の縞より速い*|24058「「赤青プラッドは白黒プラッドよりも速度が速く知覚される？」<br>24041「「赤青プラッドは白黒プラッドよりも速度が速く知覚される？」|
|色相→奥行き・凹凸|1|3|色立体視*|18191「「赤丸と水色の丸」 （1）色立体視（chromostereopsis）・・・半数以上の人は左上の赤丸と右下の水色の丸が手前に見え、残りが奥に見える。」<br>50917「In this demonstration of chromostereopsis, the red heart appears to float in front of t.」|
|彩度→明るさ|1|1|輝度が同じでも色の濃い絵が明るい|29349「対応する各画素の輝度は同じ２つの画像であるが、飽和度の高いカラー画像の方が明るく見える。」|
|彩度→彩度|1|1|彩度の対比|6839「When a small patch is surrounded by a field that is of the same color but of stronger saturation, th…」<br>11642「彩度（色の鮮やかさ）の高い色に囲まれた領域の彩度は低く見え（左図）、彩度の低い色の囲まれた領域の彩度は高く見える（右図）。」|
|傾き→明るさ|1|1|ヘルマン格子を45度回す|42561「But I discovered that when you turn the grid 45 degrees an additional visual illusion appears: you m…」|
|傾き→色相|1|1|慣れたあと、線の向きで残像の色が変わる|41952「After adapting to this plaid, vertical black test lines make the afterimage look yellow/blue, while …」|
|傾き→傾き|4|6|ツェルナー錯視・フレーザーのねじれひも・坂道錯視(となりの坂の傾き)・ツェルナー型の壁で道の坂が変わる|45009「平行な水平線に図のように短い斜線を加えると傾いて見える．」<br>6823「Horizontally aligned rows of oblique line segments, or 'twisted cords', appear to tilt in the same o…」|
|傾き→曲がり|2|5|ヘリング・ヴント(放射線の向きで外・内に曲がる)・オービソン・エーレンシュタイン|47440「2本の赤い線は外側に歪んでいるように見えるが、実際には2本とも直線。」<br>6917「The Luckiesh pattern is an optical illusion that demonstrates how bounding objects like square can a…」|
|傾き→長さ・大きさ|4|9|ミュラー・リヤー(矢羽の向き)・シェパードの机・垂直水平錯視・縞の向きで正方形が縦長・横長|1454「Optical illusion in which the orientation of arrowheads makes one line segment look longer than anot…」<br>46761「…ge shaped table-tops are identical in shape, but the more that a lozenge is seen with its long edge…」|
|傾き→奥行き・凹凸|1|1|横縞のボールは縦縞のボールよりふくらむ|26532「「ビーチボールの錯視」・・・横縞のボール（左）の方が縦縞のボール（右）よりも前後に膨らんで見える。」|
|傾き→形|1|3|同心円が渦に見える(ねじれひも)|6816「Concentric circles made up of 'twisted cords' appear to be spirals.」<br>47450「渦巻きの様に見えますが、中央を共有する複数の円の上に同心円が描かれているだけです。」|
|傾き→表情・視線|1|1|鼻・顔の向きで視線が変わる(ウォラストン)|18608「「鼻の向きだけでのウォラストン錯視（視線方向の錯視）」 左右の顔は鼻の向きを除いて同一であるが、左の顔はこちらを見ているように見え、右の顔は向かって右寄りに視線がずれて見える。」<br>12809「"Wollaston illusion" The left girl appears to gaze at you while the right one appears to see rightwa…」|
|曲がり→明るさ|1|1|ヘルマン格子の線を波打たせる|50702「The illusory spots of the Hermann grid disappear totally if a simple wiggle is introduc.」|
|曲がり→曲がり|1|1|となりの波線で平行線が曲がる(リップス)|6955「The parallel lines appear bent outward in the segments where the space between the wavy and parallel…」|
|長さ・大きさ→長さ・大きさ|5|6|エビングハウス・太い人は低く、細い人は高く・デルブーフ・下線を太くすると字が太い・わきの四角の大きさで線の長さが変わる|6811「When a circle is surrounded by larger circles, the circle appears to be smaller than it is.」<br>23018「「スリムな人の背丈の過大視」 すべての人物の上半身の高さは同じであるが、右にいくほど、すなわちスリムな方ほど、背が高く見える。」|
|長さ・大きさ→奥行き・凹凸|1|1|大きい方が近い|1029「Thus, the brain interprets the object A is closer than B because it is perceived in a larger size, a…」|
|長さ・大きさ→表情・視線|1|1|図の大きさで視線が変わる|18553「「図の大きさによる視線方向錯視」 これらの図は絵としては同じ図で大きさが異なるだけであるが、図が大きい時（上の方の図）、視線はやや下向きのように見えるのに対し、図が小さい時（下の方の図）、視線は前方に…」|
|間隔→色相|1|1|線の離れ方で補色にも同色にも寄る|11657「赤い線がある程度青い線より離れたところに置かれると、青の補色の黄色味がかって見える。」<br>11663「赤い線がある程度青い線より離れてはいるが近くに置かれると、青味がかって見える。」|
|間隔→位置|1|1|2本の線のあいだの点・短い線が寄る(ローブ)|6958「Heymans (1897) systematically established that the illusion magnitude depends on the distance betwee…」|
|間隔→動きの向き|1|1|点を近づけると動く向きが変わる|46199「But when we arrange the spots so they are closer together on the screen, they appear to move in diff…」|
|間隔→奥行き・凹凸|2|2|格子の幅を変えるとふくらむ、細くすると逆・密な側が手前|42242「Conversely, as the bands become thinner, the perceived curvature reverses, creating the impression o…」<br>11430「「密度が高い方が手前に見える仮説」の検証 （密度が高い側のキャリアは静止） 「密度が高い方が手前に見える仮説」の検証 （その2） 「密度が高い方が手前に見える仮説」の検証 （その3）（密度が低い側のキ…」|
|間隔→順番|1|1|間のすき間で、同時か交互かが変わる|46106「…s blink when the rectangles are far away or adjacent to the bars but wink when there is a gap betwe…」|
|位置→傾き|1|2|市松の列を半分ずらすと傾く|47459「・右側の図で分かるように、四角い升を上下で互い違いにするとそれだけで歪んで見えます。」<br>44974「のように白と黒の四角形が交互に水平方向に並んだ列を、少しずらして並べると、中央の水平な境目の線が右上がりに見えるというものです。」|
|位置→長さ・大きさ|4|6|ポンゾ(頂点に近い方が大きい)・ジャストロー(内側が大きい)・縦線が横線の中ほどに立つと最も長い・目の位置の点は口の位置の点より大きい|6800「The object nearer to the apex appears to be larger than the other of the same size.」<br>6834「The two curved figures are of the same size but the inner one appears to be larger than the outer on…」|
|位置→間隔|1|1|黒目が鼻側・耳側で両目の間が違う|13682「虹彩の位置が目の輪郭の鼻側にある場合（「アジア人顔」）、両眼の距離は隣の虹彩との距離と比較して大きく見える。」|
|位置→位置|1|1|中の小さい円に外の円が引かれる|16639「「蛙の卵」* *永田錯視 卵の外側の円は水平に配列されているが、中の小さい円の方に引っ張られる方向に位置がシフトして見える。」|
|位置→奥行き・凹凸|1|2|影の位置でボールが浮く|50785「The balls on the left appear to rest on the board: the ones on the right seem to float .」<br>12839「「隠されたジャストローの台形錯視」 上の図の台形が下の図の台形よりも大きく見える（ジャストローの台形錯視）がこれにすぐには気づかないのは、影が物体の空間位置の知覚に及ぼす効果のデモンストレーション（影…」|
|位置→表情・視線|1|1|目の位置を少しずらすと表情が変わる|6953「This illusion demonstrates that just a slight displacement of the positions of the eyes inwards or o…」|
|動きの有無→明るさ|1|1|動かすと灰色がまたたく(ホワイト錯視)|6908「The gray target regions in a White's illusion display appear to scintillate when they are moved acro…」|
|動きの有無→曲がり|1|1|ゆらすと鉛筆が曲がる|6791「A pencil appears to be curved like rubber when it is wiggled.」|
|動きの有無→位置|1|2|フラッシュラグ|51489「When a brief flash is presented adjacent to a moving stimulus, the flash appears to lag.」<br>117「Frame 073 from the animated gif File:Flash lag.」|
|動きの有無→奥行き・凹凸|1|1|運動立体(回すと立体になる)|51042「This movie illustrates the stereokinetic effect (that form can be perceived from motion.」|
|動きの有無→見えの有無|1|2|回り出すと色の変化が見えない|46189「When the ring begins to rotate, the dots suddenly appear to stop changing.」<br>46183「However, when the dot suddenly stops, the morphing appears surprisingly strong.」|
|動きの向き→位置|1|1|動いて見える向きに位置もずれる|12443「4 x 2 の配列の色の正方形は、それぞれ垂直・水平に整列していて、静止しているが、左右・上下に錯視的な動きをして見え、それらの錯視的動きの方向に位置がズレて見える。」|
|動きの向き→動きの向き|3|5|変化する背景の上でねじれて見える進路・回り方と逆に見える中央の粒・誘導運動(静止物が背景と動く)|46178「The paths of the spots now appear to be bent, in the direction of the background stripes.」<br>6980「Although the rotation directions of all acorns are the same, the direction of the center one is illu…」|
|動きの向き→速さ|1|1|ゆれる背景で回転が止まって見える|46253「Or does it “freeze” from time to time?」|
|動きの向き→奥行き・凹凸|1|1|影が動くと物が前後に動く|735「"Moving Cast Shadows Induce Apparent Motion in Depth".」|
|動きの向き→形|1|1|つぶしたり動かしたりで羽ばたく形|6905「The shape of a chopstick wing-like wedge appears to be distorted by vertical motion as if a bird fla…」|
|速さ→色相|1|1|速く回さないと出ない主観色|34080「The spinner needs to spin very fast in order for you to see the illusory colors.」|
|速さ→つながり|1|1|速く回すと大きな格子が小さな群れに分かれる|39135「He came to conclusion that a large grid seen rotating at a certain speed will appear to group itself…」|
|奥行き・凹凸→傾き|3|1|斜塔錯視(両眼で奥にすると強まる)・両眼で奥行きをつけると角が鋭く見える・見えの向きが変わると広がる向きも変わる筒|25401「両眼立体視して上辺が奥に見える場合、斜塔錯視が強められる。」<br>25403「しかし、隣同士両眼融合するとさらに過小視されて、かなり鋭角に見える。」|
|奥行き・凹凸→長さ・大きさ|3|4|回廊・遠近の絵で奥が大きい・階段の反転で小さく見える所が移る・両眼で奥にすると大きい・長い|44832「その結果として、右側におかれているケーキの方が大きく見えるのです。」<br>22971「その小さく見える程度は反転図形の見えに依存していて、パネル（c）のように見える時は平行四辺形６番がより小さく見え、パネル（d）のように見える時は平行四辺形１番がより小さく見える。」|
|奥行き・凹凸→位置|1|1|両眼で奥行きをつけるとポッゲンドルフが弱まる|27790「「遠近法的ポッゲンドルフ錯視が弱いS3D」 両眼立体視すると台形の右辺の延長線上に月があることになるが、月は延長線よりも左にあるように見えるが、上の図よりは変位が少ない。」|
|奥行き・凹凸→動きの有無|1|1|目だけ奥行きをずらすと揺れが減り、別に動く|25391「「『顔ガクガク錯視』の両眼立体視」 目の一対と口の一つを他の部分とは異なる奥行きに示すと、ガクガク感は減少するとともに、異なる奥行きに示した目と口が動いて見える。」|
|奥行き・凹凸→動きの向き|1|2|へこんだ顔・首が回って見える|44809「顔の部分は実際には引っ込んでいるのですが、しばらく見ていると奥行き感覚が曖昧になり、顔がでっぱって、つまり普通の顔に見えてきます。」<br>46175「Even though they have no moving parts, they create a compelling paradoxical illusion of twisting nec…」|
|奥行き・凹凸→奥行き・凹凸|1|1|となりの廊下と逆向きに見える(奥行き対比)|18167「「奥行き方向対比」 この図が廊下のように見えるという前提で、しばらく図を眺めていると、たとえば左上と右下は同じ図であるが、左上の方がより左向きの廊下のように見える。」|
|奥行き・凹凸→輪郭の有無|1|1|両眼で合わせると主観の三角が強まる|46216「… Geiger & Hiroshi Ishikawa The perception of the Kanizsa illusory triangle (first row) is strengthe…」|
|奥行き・凹凸→表情・視線|1|1|箱の裏表の見えで視線が変わる|18591「直方体を裏側から見ていると知覚すれば顔は観察者から見て右下の方向を見ているように見えるが、外側から見ていると知覚すれば顔は観察者の方を見ているように見える。」|
|輪郭の有無→明るさ|1|1|主観の円に線の円を足すと明るさが消える|47478「中心に円を足してみると、中心は明るく見えなくなる。」|
|輪郭の有無→色相|1|2|あとから出す輪郭で残像の色が変わる|46269「The perceived afterimage colors depend on the contours that are presented after the colored image.」<br>46110「Although these bubbles are colorless, they will actually appear to be colored.」|
|輪郭の有無→長さ・大きさ|1|1|輪郭が出る・消えると円が広がる・縮む|16532「Disks appear to expand or contract when their circumference contours appear or disappear, although e…」|
|図と地→明るさ|2|1|縞の図の側が明るく、地の側が暗い・図か地かで白にも黒にも見える髪と服|27191「The "grounds" of the inducing gratings appears to be dark while the "figures" (that are continual wi…」<br>18031「"Girl with black hair and black cloth and girl with white hair and white cloth: figure-ground segreg…」|
|図と地→位置|1|1|隠れる順の違いで棒の左右がずれる|46250「…n one part of a moving object goes out of view before another part, the two pieces appear misaligne…」|
|図と地→速さ|1|1|すだれ越しの雪は速い|6978「The speed of falling snows appears to be accelerated by observing them through regularly arranged oc…」|
|個数→傾き|1|1|文字の数が増えると傾きが減る|45032「5文字に比べ，6文字だとやや傾き感は少なくなりますが，傾いては見えます．」|
|個数→長さ・大きさ|1|1|分けた・詰まった側が長い(オッペル・クント)|9679「—The divided or filled space on the left appears longer than the equal space on the right.」|
|個数→動きの有無|1|1|歯の数が減ると回転が消える|7005「There are some variations of this illusion: This illusion disappears when the number of cogs decreas…」|
|順番→傾き|1|1|文字の順を逆にすると傾きも逆|12916「逆順に書くと右上がりに見える。」<br>13810「付交研科付交研科付交研科、なら右上がりに見える。」|
|つながり→明るさ|2|2|ベナリの十字(どちらに属するか)・コフカの環(くっつける・離す)|1136「The effect is explained by the so-called belongingness: One triangle belongs to the cross, while the…」<br>14004「「赤とシアンの縞のコフカの環：1ピクセル幅縞」 くっついているとリングは赤とシアンの縞に見えるが、分割されると左半分は白い半リングに、右半分は黒い半リングに見える。」|
|つながり→長さ・大きさ|1|1|筒の口として見ると楕円がずんぐりする|28390「逆に言い方をすると、円筒の上部の楕円を切り離して取り出すと細長く見える。」|
|形→奥行き・凹凸|2|1|まわりの字の形で、同じ面の向きが変わる・上に凸の部分が手前|25580「「立命館慶祥高等学校多義図形」 「立命館慶祥高等学校」と書かれた白い部分は上下で一致しているが、上の図ではそれは右下を向いているように見え、下の図では左上を向いているように見える。」<br>29991「静止フレームでは、形として上に凸の部分が手前に見える。」|
|形→表情・視線|1|1|口や眉で目の表情が変わる|18655「それ単独ではこわい目（左上）も、口が笑っていると笑った目に見える（右上）。」<br>18649「どの画像も目は同じに描かれているが、口や眉に影響されて目が笑ったり困ったりするように見える。」|
|時間→位置|1|1|重力レンズ錯視(点を遅らせると逆)|6985「…lusion), or as a trapezoid when target dots are presented slightly after inducer circles (Anti-Grav…」|
|時間→動きの有無|1|1|見せる長さで回転が見えたり消えたりする|28234「黒のマス目は「見えなかった」条件、白のマス目は「見えた」条件 イメージとブランクを合わせて25ms（3フレーム）以下の時は錯視的回転は見られないが、それを超えると観察できるようになる。」<br>28236「イメージの提示時間が短い場合（50ms以下）は、1回に3分の1周（120º）以上回転して見える。」|
|時間→つながり|1|1|交互の間隔で1つの往復か2つの点滅か|747「At long time intervals, one dot moving back and forth is perceived--the "one stream" percept.」|
|画像の向き→明るさ|1|1|左右を裏返すと明るく見える顔|19660「「るくるんとカンちゃんの錯視」 照明は左から当たっているように見える画像（下段）の方がその左右反転画像（上段）よりも明るく見える。」|
|画像の向き→長さ・大きさ|1|2|さかさ顔・さかさの手の大きさ、指の長さ|6981「…entical pictures of a hand, but the hand in the upside-down image (left pic) looks having shorter f…」<br>18754「Poser 7 Near_me 「さかさま顔の過大視・3Dモデル版」 上下の顔の大きさは同じであるが、下の方が大きく見える。」|
|画像の向き→奥行き・凹凸|1|3|クレーター錯視(上下を返すと凹凸が逆)|15742「クレーターの写真（左）をさかさまにすると、クレーターが出っ張って見える（右）。」<br>535「This is 1968 photograph taken of the Moon's crater Goclenius during the Apollo 8 mission rotated to …」|
|画像の向き→形|2|5|鏡に映すと別の形(見る向き)・さかさにすると別の絵|45183「「変身するガレージ屋根」 屋根が鏡の中では別の形に見えます。」<br>32307「Answer: A drawing that looks like an owl right way up and like a pig when turned upside down.」|
|画像の向き→表情・視線|2|3|トンプソン・サッチャー(さかさ顔の表情)・左右を返すと視線が変わる|46202「… Peter Thompson) It is well-known that faces are more difficult to recognise when they’re upside-do…」<br>18661「「鏡映反転による視線の錯視」 左右は鏡映反転画像であるが、左の人物は観察者を見ているように見えるが、右の人物は観察者の左側を見ているように見える。」|
|視野の場所→明るさ|1|1|見つめる所だけ青が暗い(マクスウェル斑)|23932「「マクスウェルのスポット（Maxwell's spot）の大きさ測定用のランダムドット画像 2」 このランダムドットは青（R0, G0, B255）と暗い緑（R0, G65, B0）でできているが、中…」<br>23937「「マクスウェルのスポット（Maxwell's spot）が観察できる星形画像」 中心視では星形は明るい緑に見え、そのあたりの背景の青は少し暗く（濃く）、あるいは紫色に見える。」|
|視野の場所→色相|1|1|見つめる所と周りで色が違う|14510「"Ring of blue dots" When viewing the central dot, its color appears to be purple-blue while the ring…」<br>21406「「赤いきらめきと白いきらめき」 視線を向けているところ（中心視）では赤いきらめきが見え、周辺視では白いきらめきが見える。」|
|視野の場所→彩度|1|1|見つめると青が濃い|13909「"Enhancement of blue" Blue circles appear to be enhanced in saturation when seen in the central visi…」|
|視野の場所→長さ・大きさ|1|1|周辺で見ると小さい|23212「" Ben diagram" Each yellow shape appears to be smaller when seen in the peripheral vision.」|
|視野の場所→動きの有無|1|2|周辺で見ると回る|18431「"Blue eggs" 1024 x 768 pixels The image appears to rotate when you see this image in the peripheral …」<br>21829「"Stealthy rotation" The circle appears to rotate counterclockwise when seen in peripheral vision.」|
|視野の場所→動きの向き|1|1|至近で見つめると回る向きが逆|12430「「接近観察による中心視で見えるフレーザー・ウィルコックス錯視風の錯視」 ディスプレーから30cm程度の至近距離で眺めると、中心視で捉えた円盤が反時計回りに回転して見える（周辺視の円盤は時計回り）。」|
|視野の場所→形|2|3|見つめると円が多角形・周辺で次々出る顔がゆがむ|6972「Surrounding circles will be perceived as polygons.」<br>46174「But, if you stare at the cross, the faces quickly turn ugly.」|
|視野の場所→見えの有無|1|1|見つめると消える・離れると消える点|18959「"Tatewaku extinction illusion 2" *Tatewaku = a Japanese pattern Colored dots appear to disappear if …」<br>18963「"Sakura" The red dots placed off the center of sight appear to vanish.」|
|ぼけ・見る距離→明るさ|1|1|近すぎ・遠すぎると交点の黒い点が消える|33212「The dark dots will even disappear if you are too close or too far from the image and that can make t…」|
|ぼけ・見る距離→色相|1|1|遠くから・ぼかすと色が変わる(並置混色)|23595「遠くから見ると、白のハートと黒のハートに見える。」<br>23533「「遠くから見るとハートが赤や水色に見える錯視」 近くで見るとハートは黒く見えるが、遠くから見るか（めがねをはずすなどして）ぼけた画像で見ると左のハートは赤く、右のハートは水色に見える。」|
|ぼけ・見る距離→傾き|1|1|見る距離で傾きの出方が変わる文字列|45073「見る距離によって錯視量の異なる文字列傾斜錯視 ― (2012年12月) 遠くから見たら傾いて見える文字列傾斜錯視、近くで見ると傾いて見える錯視など、ちょっとマニアックな文字列傾斜錯視です。」|
|ぼけ・見る距離→動きの有無|1|1|ぼかすと要素が流れる|46529「In the blurred version of the movie, the elements drift from side to side, and appear to change in d…」|
|ぼけ・見る距離→速さ|1|1|ぼけると2倍速い|46162「Our illusion demonstrates that the perceived speed of objects can go twice as fast as their actual s…」|
|ぼけ・見る距離→奥行き・凹凸|1|1|遠くではへこみ、近くでは浮く|16663「「浮かぶゼロ」 遠くから見ると、青い「ゼロ」がへこんでいるように見えます。」|
|ぼけ・見る距離→形|1|4|近くと遠くで別の絵|16260「「高知城と金閣」 この図を近くで見ると高知城が見え、遠くから見ると金閣が見える。」<br>44747「目をつぶってすました表情が笑顔へと変わっていくように見えましたか？」|
|ぼけ・見る距離→表情・視線|1|3|近くと遠くで視線・表情が逆|25494「「どっちを見ているのかわからない人」 この画像を近くで見ると、人物にとって右側を見ているように見えるが、遠くから見たり、メガネをかけている人はメガネをはずして見ると、左側を見ているように見える。」<br>44400「However, if you stand away from your computer screen and squint at the photo, the expressions will a…」|
|見る人の動き→明るさ|1|1|近づく・離れると明るさが変わる輪|19669「「明るさ変調リング」 中央を見ながら図に目を近づけると、上と下の扇は連動して明るく、やや黄色っぽく見え、右と左の扇は連動して暗く、やや青みがかって見える。」<br>19667「フレーザー・ウィルコックス錯視図形風刺激による主観色のフィリング・イン（中村効果） 中央を見ながら目を図に近づけると上半分が下半分よりも暗く見え、遠ざかる時は下半分が上半分よりも暗く見える。」|
|見る人の動き→色相|1|1|近づく・離れると赤・青に見える|13402「「発熱」 中心を見ながら目を近づけると、リングが赤く見える。」|
|見る人の動き→長さ・大きさ|1|1|近づいて止まると広がる|20097「「タコノマクラ」 図の真ん中を見ながら目を急に近づけて急に止めると、その直後に円がちょっと拡大して見える。」<br>28380「接近を止めた直後、ランダムドットは少し拡大して見える。」|
|見る人の動き→動きの有無|1|2|図をゆらすと浮いて動く|44946「錯視の科学館の浮遊錯視（新井・新井），Copyright Hitoshi Arai, March, 2011 錯視画像の見方： 画像を上下に動かすと文字が左右に浮遊して見えます．」<br>44948「Arai, 2012) 錯視画像の見方：画像をゆっくりと（なるべく滑らかに）上下に動かすと、花が左右に動いて見えます。」|
|見る人の動き→動きの向き|2|3|ピンナ錯視(近づく・離れるで向きが逆)・まばたきで逆に回る|44795「一番外側に配置されたパターン群は、頭を近づける時に反時計回りに動き、遠ざかる時には時計回りに動いて見えます。」<br>24097「ところが、まばたきを続けながら見ると、反対方向に回転して見える。」|
|見る人の動き→速さ|2|2|目で追うと内の物より外の物が速い・目で追うと背景の広がりが弱まる|6993「When you pursue an object rotating in the inner circle, the outer object is perceived moving faster …」<br>46223「…h your eyes, notice that the expanding/contracting motion in the background appears to be attenuate…」|
|順応→明るさ|2|1|明るさの変化に慣れたあとの逆の変化・輪郭の点滅に慣れたあとの明るさのむら|42160「You should see an aftereffect of apparent dimming (above) and apparent brightening (below).」<br>42058「Following flicker adaptation, not only has the left edge of the disk disappeared, but also a brightn…」|
|順応→色相|1|4|色の残像|149「An afterimage with opponent colors (according to Hering's theory) appears.」<br>46222「A fellow of infinite jest, of most excellent fancy; he hath borne me on his back a thousand times; a…」|
|順応→長さ・大きさ|1|1|大きい字に慣れたあとの字の大きさ|33134「…o the + symbol in the “A” diagram and the letter “A” on the left side should appear to be bigger to…」|
|順応→動きの向き|1|2|運動残効|38554「When you stare at a waterfall for a few minutes, and look away, the still world around you appears t…」<br>20798「静止させると反対方向に動いて見える運動残効が発生する。」|
|順応→つながり|1|1|見ているうちに点の対が大きな四角に組み直る|42037「…pairs of dots, each rotating about their common center, but after a while it perceptually reorganiz…」|
|順応→見えの有無|1|3|見続けると消える(トロクスラー)|6968「If you fixate the center point for a while, the symbols, which represent worldly desire will disappe…」<br>1820「When viewing the picture in full resolution from a close distance the colour differences will disapp…」|
|注意→明るさ|1|1|注意を向けた円の明るさが変わる|46238「The attended disk appears to change brightness.」|
|注意→色相|1|1|注意を向けた形いっぱいに色が広がる|46170「Peter Tse Dartmouth College, USA (© 2012 Peter Tse) Attention can influence the color that you perce…」|
|注意→位置|1|1|片側に注意すると矢羽の先のずれが逆になる(盛永)|27675「On the other hand, the perceived alignment of the tips is reversed (Morinaga misalignment illusion) …」|
|注意→順番|1|1|注意した側が先に見える|16834「Focal visual attention produces illusory temporal order and motion sensation.」|
|めがね(光学)→傾き|1|1|色の収差で傾く(めがねの端で見る)|10577「たとえば、凹レンズの人は、メガネの上の端を通してこの図を見ると、上のブロックでは、反時計回りに水平のエッジが傾いて見える。」<br>16824「近視用のめがねをかけている人は、上目つかいに眺めると、ブロックは上から左・右・左・右・左に傾いて見える。」|

## 表5 A不明

|A→B|種類|作者|種類の名前|代表の番号と原文|
|---|---|---|---|---|
|A不明→明るさ|2|9|チェッカーシャドー・きらめき格子・ヘルマン格子(そのもの)|50671「The squares marked A and B are the same shade of grey, yet they appear different.」<br>6817「Illusory dark blobs appear at the crosses of white streets.」|
|A不明→色相|1|2|赤い光のあとの白い鳥が赤い|38554「A white dove flying across the sky seems to turn red seconds after the flash, showing that an afteri…」<br>31621「The white dove on a red back ground is replaced by a white dove on a white background, but it looks …」|
|A不明→傾き|1|3|斜塔錯視(写真を並べる)|46799「Does Big Ben look like it’s leaning over more in the right hand image than in the left hand one?」<br>25096「"Leaning-Threefold-Tower of the Gansen-ji temple" The left tower appears to incline more than the ri…」|
|A不明→曲がり|2|2|白黒の点を置いた市松のふくらみ・円と四角が互いの動きでゆがむ|51092「All lines are parallel but seem to curve into a sphere because of the white dots」<br>33520「If you now follow the outer dot, the square suddenly seems curved inward !」|
|A不明→長さ・大きさ|2|4|月の錯視・隠れた側が縮む(アモーダル縮小)|709「The moon looks larger near distant buildings than nearby ones in this simulated moon illusion by CMG…」<br>13615「「ブレンターノ型ミュラー＝リヤー錯視風のアモーダル縮小とアモーダル拡大」 左右の正方形は同じ大きさであるが、左側は細く見える。」|
|A不明→間隔|2|1|動く四角の間の広さ(横に線がかかる側)・となりの縞の幅で線の間が広く見える|16562「The spacing between the upper two rectangles appears to be larger than that between the lower two.」<br>23919「Furthermore, the interval of the line segments of the former appears to be larger than that of the l…」|
|A不明→位置|2|5|ポッゲンドルフ・角の先・三角の中点が寄って見える|6833「The two oblique line segments are aligned but the upper one appears to shift upward.」<br>46714「The yellow dot is just half way up the vertical height of the triangle, but looks decidedly nearer t…」|
|A不明→動きの有無|3|4|静止画の回転・流れ(原因の記述なし)・オオウチ錯視・目と口を2組にすると揺れる|47665「Do you perceive motion on this static image as your eyes move around these four squares?」<br>44999「丸くなっている部分と地の部分がスライドしているように動いて見えませんか．」|
|A不明→動きの向き|1|1|線運動(点を先に出すとそこから伸びる)|739「The illusion is that the line does not appear all at once but appears to "grow" away from its associ…」|
|A不明→奥行き・凹凸|2|6|ネッカー・シュレーダー・マッハの反転・へこんだ面が出て見える(ホロウマスク)|31566「One's experience seems to "flip" from being as of a cube pointing down and left to a cube pointing u…」<br>577「Illustration of an optical illusion: as the mask rotates the concave face is perceived like a convex…」|
|A不明→輪郭の有無|1|5|カニッツァ・エーレンシュタインの主観輪郭|45045「カニッツァの三角形（Kanizsa, 1955） 三つの黒いパックマンに支えられたような白い三角形が見えませんが？」<br>6825「An illusory triangle appears to be in front of three black circles and a line-drawing triangle, thou…」|
|A不明→図と地|1|2|ルビンの壺|31595「Rubin's Vase Ambiguous Figure: The figure in the image can appear as a vase or two faces directly op…」<br>46850「The most famous demonstration of figure/ground reversal is the faces/vase illusion: We can see this …」|
|A不明→個数|1|1|となりの縞の幅で線の数が少なく見える|23919「Moreover, the number of the line segments of the former appears to be fewer than that of the line se…」|
|A不明→つながり|2|5|不可能図形・無限階段・動きの透明で同時に見える|31480「You should experience a sense of perceptual confusion as you note the paradoxical nature of the depi…」<br>51662「An example of how motion transparency promotes synchronous perceptual binding.」|
|A不明→形|1|1|表面のもようを変えると形がゆがむ|6930「The form of an object appears to be distorted by changing surface texture.」|
|A不明→見えの有無|1|2|運動の中の黄色い点が消える|51547「Motion induced blindness: the three yellow dots in this image disappear when fixating u.」<br>741「Note that the yellow dots have disappeared after a while – either one by one, or in pairs simultaneo…」|
|A不明→表情・視線|1|1|回って見える向きに視線が寄る|23293「このリングが目に見えると、向かって左を見ているように見える。」|

## 数えにくかった所

1. **明暗の「並ぶ順」**。蛇の回転などは、明るさの値ではなく並び方が効いています。「明るさ」に入れました。「順番」に入れると、明るさ→動きの向きが減り、順番の行が増えます。
2. **色と明るさが一緒に変わる対**。色を変えた図は、たいてい明るさも変わっています。*印の4種類は「色相」に入れましたが、「明るさ」かもしれません。「逆」膨張色の図(26895)には、色ではなく明るさの差のせいだと書いてあるので、明るさに入れました。
3. **傾きか、形か、位置か**。ミュラー・リヤーの矢羽は「傾き」、ポンゾは「頂点への近さ=位置」としました。奥行きと取る人もいるはずです。
4. **奥行き**。描かれた遠近か、見えた奥行きかを分けられません。見えた奥行きだけが変わると分かるのは、階段の反転(22971)、両眼で見る図(25399、25401)、箱の裏表(18591)、筒の向きの反転(25093)くらいです。
5. **「輪郭の有無」「図と地」「つながり」** は、境目がはっきりしません。ベナリの十字とコフカの環は「つながり」に入れました。
6. **一番有名なものほど A が書いてない**。ポッゲンドルフ、カニッツァ、オオウチ、きらめき格子、チェッカーシャドーの記述は、「こう見える」だけで、何を変えると変わるかを書いていませんでした。
7. **「述」と「対」の強さは同じでない**。「述」は変えると見えが変わると書いてあるもの、「対」は片方の量だけ違うと書いてある対です。作者が一人で見て書いただけのものも多く、測ったものとは限りません。csv の evidence の列に分けてあります。
8. **作者の数は少なめ**。一覧に挙げた番号の作者だけを数えました。作者名のないサイトは、1つのサイトで1人としました。有名な錯視では、紹介した人の数で、発見した人の数ではありません。
9. **種類の切り方は私の判断**です。たとえば明るさ→動きの向きの6種類は、3種類とも数えられます。
10. **記述どうしが食い違う**ものもあります。ポッゲンドルフは、立体で見ると弱まる(27790)という人と、弱まらない(46696)という人がいます。奥行き→位置に1と数えました。
11. 音、肌の感じ、手品、写真の見まちがい、「鏡の物は見えるより近い」という注意書きは外しました。
