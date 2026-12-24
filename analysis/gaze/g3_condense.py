"""読む量を減らす: 文の単位で重なりを除き、書誌・著作権・日付だけの文を落とす。見え方の文は選ばずに全部残す。"""
import re,sys
D='data/analysis/gaze1/'
for s in sys.argv[1:]:
    seen=set();out=[];last=None
    for l in open(D+s+'.txt'):
        m=re.match(r'\[(\d+)\] <([^>]*)> (.*)',l); i,p,t=m.groups()
        t=t.replace('||',' '); keep=[]
        for x in re.split(r'(?<=[。．!?！？])\s*|(?<=[a-z\)]\.)\s+(?=[A-Z"“])',t):
            x=re.sub(r'(Copyright|©|\(c\)|Produced by|Drawn by|Photo by).{0,70}?(\d{4}( ?\([^)]*\))?|$)','',x).strip()
            k=re.sub(r'[\W\d]+','',x.lower())
            if len(k)<9 or k in seen: continue
            if re.search(r'(Journal|Perception|Vision Research|Psycholog\w+|Nature|Science|Press|Zeitschrift|研究|学会|出版)[^a-z]{0,6}.{0,25}\d',x) and re.search(r'\((19|20)\d\d\)|\d+[-–]\d+',x): continue
            if re.search(r'^(https?|www)|@|\.(jpg|swf|gif|png)$|クリック|^[A-Z][a-z]+, [A-Z]\.',x): continue
            seen.add(k); keep.append(x)
        if keep: out.append((f'<{p[:18]}>\n' if p!=last else '')+i+' '+' '.join(keep)[:600]); last=p
    open(D+s+'_c.txt','w').write('\n'.join(out)); print(s,len(out),sum(map(len,out)),len('\n'.join(out).encode()))
