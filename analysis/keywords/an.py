import json,glob,re,collections,statistics
rows={}
for f in glob.glob('r_*.json'):
    try: d=json.load(open(f))
    except: continue
    q=open(f.replace('.json','.q')).read().strip()
    for e in d.get('entries') or []:
        if not e or not e.get('id'): continue
        rows[e['id']]=dict(id=e['id'],t=e.get('title') or '',v=e.get('view_count'),d=e.get('duration'),q=q,url=e.get('url') or '')
R=[r for r in rows.values() if r['v'] is not None]
S=[r for r in R if (r['d'] is not None and r['d']<=180) or '/shorts/' in r['url']]
print('unique',len(rows),'with views',len(R),'shorts',len(S))
json.dump(S,open('shorts.json','w'),ensure_ascii=False)
med=statistics.median([r['v'] for r in S]); print('median',med, '>=1M',sum(r['v']>=1e6 for r in S),'>=10M',sum(r['v']>=1e7 for r in S))
def toks(t):
    t=t.lower()
    out=set(re.findall(r'#[\w぀-ヿ一-鿿]+',t))
    tt=re.sub(r'#[\w぀-ヿ一-鿿]+',' ',t)
    out|=set(w for w in re.findall(r"[a-z][a-z']+",tt) if len(w)>2)
    out|=set(re.findall(r'[゠-ヿ]{2,}|[一-鿿]{1,4}|[぀-ゟ]{3,}',tt))
    out|=set(c for c in tt if ord(c)>0x2000 and not re.match(r'[぀-ヿ一-鿿]',c) and c.strip())  # emoji/symbols
    return out
top=[r for r in S if r['v']>=1e6]; rest=[r for r in S if r['v']<1e6]
ct=collections.Counter(); cr=collections.Counter(); 
for r in top: ct.update(toks(r['t']))
for r in rest: cr.update(toks(r['t']))
allc=collections.Counter(); vs=collections.defaultdict(list)
for r in S:
    for w in toks(r['t']): vs[w].append(r['v'])
stop=set('the and for you with this that are your from what when how not but his her who its was has have they all just one can out get our new'.split())
res=[]
for w,l in vs.items():
    if len(l)<12 or w in stop: continue
    res.append((w,len(l),statistics.median(l),sum(v>=1e6 for v in l)/len(l)))
res.sort(key=lambda x:-x[2])
print('\n# words by median views (n>=12)')
for w,n,m,p in res[:60]: print(f'{w}\t{n}\tmed={m:,.0f}\t1M+={p:.0%}')
print('\n# bottom')
for w,n,m,p in res[-25:]: print(f'{w}\t{n}\tmed={m:,.0f}\t1M+={p:.0%}')
# title length, emoji, hashtag count
def feat(r):
    t=r['t']; return dict(len=len(t), hashtags=len(re.findall('#',t)), emoji=sum(1 for c in t if ord(c)>0x1F000), jp=bool(re.search(r'[぀-ヿ]',t)))
for name,cond in [('has emoji',lambda f:f['emoji']>0),('no emoji',lambda f:f['emoji']==0),('0 hashtags',lambda f:f['hashtags']==0),('1-3 hashtags',lambda f:1<=f['hashtags']<=3),('4+ hashtags',lambda f:f['hashtags']>=4),('jp',lambda f:f['jp']),('en',lambda f:not f['jp']),('len<=40',lambda f:f['len']<=40),('len41-70',lambda f:40<f['len']<=70),('len>70',lambda f:f['len']>70)]:
    l=[r['v'] for r in S if cond(feat(r))]
    print(name,len(l),f'{statistics.median(l):,.0f}', f'{sum(v>=1e6 for v in l)/len(l):.0%}')
print('\n# top 40 titles')
for r in sorted(S,key=lambda r:-r['v'])[:40]: print(f"{r['v']:>12,} | {r['t'][:100]}")

print('\n\n===== within-query percentile =====')
byq=collections.defaultdict(list)
for f in glob.glob('r_*.json'):
    try: d=json.load(open(f))
    except: continue
    q=open(f.replace('.json','.q')).read().strip()
    for e in d.get('entries') or []:
        if e and e.get('view_count') is not None and ((e.get('duration') or 999)<=180 or '/shorts/' in (e.get('url') or '')):
            byq[q].append(e)
pct=collections.defaultdict(list)
for q,l in byq.items():
    if len(l)<15: continue
    l=sorted(l,key=lambda e:e['view_count'])
    for i,e in enumerate(l):
        p=i/(len(l)-1)
        for w in toks(e.get('title') or ''): pct[w].append(p)
res=[(w,len(l),sum(l)/len(l)) for w,l in pct.items() if len(l)>=15 and w not in stop]
res.sort(key=lambda x:-x[2])
for w,n,p in res[:45]: print(f'{w}\t{n}\t{p:.2f}')
print('...')
for w,n,p in res[-30:]: print(f'{w}\t{n}\t{p:.2f}')
# hashtags count within query
hp=collections.defaultdict(list)
for q,l in byq.items():
    if len(l)<15: continue
    l=sorted(l,key=lambda e:e['view_count'])
    for i,e in enumerate(l):
        n=len(re.findall('#',e.get('title') or '')); k='0' if n==0 else '1-2' if n<=2 else '3+'
        hp[k].append(i/(len(l)-1))
print({k:(len(v),round(sum(v)/len(v),2)) for k,v in hp.items()})
