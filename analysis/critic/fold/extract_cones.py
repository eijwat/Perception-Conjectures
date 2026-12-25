"""公開の錐体感度(Stockman & Sharpe 2000, 2度, 1 nm)を colour-science の cmfs.py から文字として取り出す。
使い方: python3 -I extract_cones.py cmfs.txt cones2deg.csv"""
import re,sys
t=open(sys.argv[1]).read()
b=t.split('"Stockman & Sharpe 2 Degree Cone Fundamentals": {',1)[1].split('},',1)[0]
r=re.findall(r'(\d{3}):\s*\(\s*([^,]+),\s*([^,]+),\s*([^,)]+),?\s*\)',b)
with open(sys.argv[2],'w') as f:
    f.write('nm,L,M,S\n')
    for x in r: f.write(','.join(y.strip() for y in x)+'\n')
print(len(r),r[0],r[-1])
