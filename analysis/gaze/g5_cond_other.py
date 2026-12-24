import re,sys
D='/home/deephp/Claude/Perception-Conjectures/data/analysis/gaze1/'
src=open('/home/deephp/Claude/Perception-Conjectures/analysis/gaze/g4_cond.py').read()
K=re.compile(re.search(r"re\.compile\(r'(.*?)',re\.I",src,re.S).group(1),re.I)
P=re.compile(r'appear|seem|look|perceiv|see |illus|color|colour|move|motion|bright|dark|erschein|sehen|schein|見え',re.I)
for s in sys.argv[2:]:
    for l in open(D+s+'_c.txt'):
        if l.startswith('<'): continue
        ss=[x for x in re.split(r'(?<=[.!?。])\s+',l.strip()) if K.search(x) and P.search(x)]
        if ss: print(l.split()[0],' '.join(ss)[:int(sys.argv[1])])
