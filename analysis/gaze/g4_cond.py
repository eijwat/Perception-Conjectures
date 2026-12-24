"""北岡の眺める分は量が多いので、条件・変化・否定・時間・距離・注意を述べた文だけを残す(どの錯視かでは選ばない)。"""
import re
D='/home/deephp/Claude/Perception-Conjectures/data/analysis/gaze1/'
K=re.compile(r'消え|逆|反対|変わ|弱|強く|強い|ない|なる|しかし|けど|だが|ただ|なぜ|ふしぎ|不思議|謎|時々|時間|しばらく|まばたき|瞬き|離れ|近づ|遠く|片目|両眼|注意|人によ|個人差|私|どちら|両方|同時|だけ|むしろ|意外|おもしろ|面白|順|先に|後に|残|暗い所|周辺|中心視|vanish|disappear|revers|opposite|weak|strong|not |never|but |however|though I|interest|strange|myster|wonder|unknown|unexpected|surpris|only|when |while|if |after|before|depend|individual|some (people|observer)|person|blink|distance|attention|both|simultan|alternat|sometimes|either|fail|less |more ',re.I)
out=[];p=''
for l in open(D+'kitaoka_c.txt'):
    l=l.rstrip('\n')
    if l.startswith('<'): p=l; continue
    if K.search(l) and len(l)>28: out.append((p+'\n' if p else '')+l[:420]); p=''
open(D+'kitaoka_k.txt','w').write('\n'.join(out)); print(len(out),sum(map(len,out)))
