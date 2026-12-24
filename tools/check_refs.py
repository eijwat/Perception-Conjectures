"""references.csv の全文献を DOI 登録情報 / arXiv と照合する(題名と年)。
前回 OK で、引用文も URL も変わっていないものは飛ばす。全件やり直すときは --all。"""
import os, sys, pandas as pd, re, json, html, urllib.request, urllib.parse, difflib, concurrent.futures as cf, time
D='data/literature/'; d=pd.read_csv(D+'references.csv')
UA={'User-Agent':'reference-checker/1.0'}
def get(u,h={}):
    for i in range(2):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={**UA,**h}),timeout=12).read().decode('utf8','replace')
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(2*(i+1))
        except Exception: time.sleep(2*(i+1))
    return ''
n=lambda s: re.sub(r'\W+',' ',re.sub(r'<[^>]+>','',html.unescape(s or '')).lower()).strip()
doi=lambda u: u.split('doi.org/')[1].lower() if isinstance(u,str) and 'doi.org/' in u else None
CR={}
def lookup(dois):
    # OpenAlex へ 40 件ずつまとめて聞く(Crossref は回数制限 429 が出やすい)
    for i in range(0,len(dois),40):
        q=urllib.parse.urlencode({'filter':'doi:'+'|'.join(dois[i:i+40]),'per-page':100,'select':'doi,title,publication_year'})
        t=get('https://api.openalex.org/works?'+q)
        for j in (json.loads(t)['results'] if t else []):
            if j.get('title'): CR[doi(j['doi'])]={'title':j['title'],'issued':{'date-parts':[[j['publication_year']]]}}
def chk(r):
    if not isinstance(r.url,str) or not ('doi.org/' in r.url or 'arxiv.org' in r.url): return 'NO_ID','',None,0
    u=r.url
    if 'arxiv.org' in u:
        t=get(u); m=re.search(r'<title>\[[^\]]+\]\s*(.*?)</title>',t or '',re.S); title=m.group(1) if m else ''; yr=None
    else:
        t=json.dumps(CR[doi(u)]) if doi(u) in CR else get('https://doi.org/'+urllib.parse.quote(u.split('doi.org/')[1],safe='/()'),{'Accept':'application/vnd.citationstyles.csl+json'})
        if t is None: return 'NOT_FOUND','',None,0
        try: j=json.loads(t)
        except Exception: return 'UNCHECKED','',None,0
        title=j.get('title') or ''; title=title[0] if isinstance(title,list) and title else title
        yr=((j.get('issued') or {}).get('date-parts') or [[None]])[0][0]
    if not title: return 'UNCHECKED','',yr,0
    a,b=n(title),n(r.citation); s=1.0 if a in b else sum(w in b.split() for w in a.split())/max(1,len(a.split()))
    return ('OK' if s>=.8 else 'TITLE_DIFF'),title,yr,round(s,2)
P=D+'reference_check.csv'; old={}
if os.path.exists(P) and '--all' not in sys.argv:
    q=pd.read_csv(P); q=q[q.check=='OK']
    old={(x.citation,x.url):(x.check,x.reg_title,x.reg_year,x.score) for x in q.itertuples()}
def one(r): return old.get((r.citation,r.url)) or chk(r)
lookup([doi(x.url) for x in d.itertuples() if doi(x.url) and (x.citation,x.url) not in old])
print('OpenAlex で見つかった件数',len(CR))
with cf.ThreadPoolExecutor(3) as p: R=list(p.map(one,[r for _,r in d.iterrows()]))
print('前回の結果を使った件数',sum((r.citation,r.url) in old for r in d.itertuples()))
o=d[['citation','year','url']].copy(); o[['check','reg_title','reg_year','score']]=R
o.to_csv(D+'reference_check.csv',index=False)
print(o.check.value_counts().to_string())
b=o[o.check!='OK']; print(b[['citation','url','check','reg_title','score']].to_string(max_colwidth=130))
y=o[(o.reg_year.notna())&((o.reg_year.astype(float)-o.year.astype(float)).abs()>1)]; print('年のずれ>1:'); print(y[['citation','reg_year']].to_string(max_colwidth=120))
