import json, csv, collections as C, statistics as S
d=json.load(open('companyfounders_ed.json')); o=json.load(open('corgs.json')); o.update(json.load(open('corgs2.json')))
L={};[L.update(json.load(open(f))) for f in ['labels.json','labels2.json','labels3.json','labels4.json']]
fo=json.load(open('father_occ.json'))
rank={r['p'].rsplit('/',1)[1]:(int(r['cs']),r['o'].rsplit('/',1)[1]) for r in csv.DictReader(open('c.csv'))}
BIZ={'entrepreneur','businessperson','industrialist','business executive','banker','financier','merchant','investor','chief executive officer','manufacturer','publisher','business magnate','venture capitalist','real estate developer','shipowner','trader','hotelier','restaurateur','fashion designer','engineer','inventor','computer scientist','programmer','software engineer','media proprietor','executive','economist','car designer','aircraft designer','brewer','jeweler','retailer','shopkeeper','stockbroker','hedge fund manager','chef','perfumer','watchmaker','automotive engineer','mechanical engineer','electrical engineer','chemist','pharmacist'}
CORE={'entrepreneur','businessperson','industrialist','banker','financier','merchant','investor','business executive'}
POL={'politician','monarch','sovereign','military officer','statesperson','diplomat','aristocrat','military leader'}
TECH={'engineer','inventor','computer scientist','programmer','software engineer','chemist','physicist','mechanical engineer','electrical engineer','automotive engineer','aircraft designer','car designer','mathematician','pharmacist'}
BIZF={'businessperson','entrepreneur','industrialist','banker','merchant','financier','investor','business executive','manufacturer','businessman'}
ELITE={'Harvard University','Stanford University','Massachusetts Institute of Technology','Harvard Business School','Harvard College','Princeton University','Yale University','Columbia University','University of Pennsylvania','The Wharton School','Cornell University','Stanford Graduate School of Business','University of Cambridge','University of Oxford','École polytechnique','University of California, Berkeley','California Institute of Technology','University of Tokyo','Tsinghua University','Peking University','Indian Institutes of Technology','Brown University','Dartmouth College','Yale Law School','Harvard Law School'}
def yr(c):
    try: t=c[0]['time']; return int(t[1:5])*(-1 if t[0]=='-' else 1)
    except Exception: return None
def ids(v,p): return [x['id'] for x in v['claims'][p] if isinstance(x,dict) and 'id' in x]
sel=[]
for q,v in d.items():
    occ={L.get(x,x) for x in ids(v,'P106')}
    if (occ & BIZ) and not ((occ & POL) and not (occ & CORE)): sel.append(q)
sel.sort(key=lambda q:(-rank.get(q,(0,''))[0], -d[q]['sl'])); sel=sel[:1000]
rows=[]
for q in sel:
    v=d[q]; occ={L.get(x,x) for x in ids(v,'P106')}; b=yr(v['claims']['P569'])
    incs=[int(i[:4]) for _,i in o.get(q,[]) if i and i[0] in '0123456789']
    af=(min(incs)-b) if (b and incs and 12<=min(incs)-b<=90) else None
    sch=[L.get(x,x) for x in ids(v,'P69')]
    fath=ids(v,'P22')
    rows.append(dict(qid=q,name=v['label'],ja=v.get('ja'),born=b,gender=(L.get(ids(v,'P21')[0]) if ids(v,'P21') else None),
        country=(L.get(ids(v,'P27')[0]) if ids(v,'P27') else None),n_citizenships=len(ids(v,'P27')),
        main_company=L.get(rank.get(q,(0,''))[1]) or rank.get(q,(0,''))[1],company_sitelinks=rank.get(q,(0,''))[0],
        n_orgs_founded=len({x for x,_ in o.get(q,[])}),age_first_founding=af,schools='; '.join(sch),
        elite_school=bool(set(sch)&ELITE),tech_background=bool(occ&TECH),notable_father=bool(fath),
        father_business=any(BIZF & set(fo.get(f,[])) for f in fath),occupations='; '.join(sorted(occ))))
json.dump(rows,open('final_founders.json','w'),ensure_ascii=False)
N=len(rows); pct=lambda k: f"{sum(1 for r in rows if r[k])} ({round(100*sum(1 for r in rows if r[k])/N)}%)"
print('N',N); print('names',[r['name'] for r in rows[:60]])
print('gender',C.Counter(r['gender'] for r in rows))
print('country',C.Counter(r['country'] for r in rows).most_common(12))
print('born',sorted(C.Counter((r['born']//25)*25 for r in rows if r['born']).items()))
for k in ['elite_school','tech_background','notable_father','father_business']: print(k,pct(k))
print('has school data',sum(1 for r in rows if r['schools']))
print('2+ citizenships',sum(1 for r in rows if r['n_citizenships']>=2))
print('2+ orgs',sum(1 for r in rows if r['n_orgs_founded']>=2))
for lab,f in [('all',lambda r:True),('born<1900',lambda r:r['born'] and r['born']<1900),('1900-1949',lambda r:r['born'] and 1900<=r['born']<1950),('1950+',lambda r:r['born'] and r['born']>=1950)]:
    a=sorted(r['age_first_founding'] for r in rows if f(r) and r['age_first_founding'])
    if a: print(lab,'n',len(a),'median',S.median(a),'IQR',a[len(a)//4],a[3*len(a)//4],'<25',round(100*sum(x<25 for x in a)/len(a)),'%','45+',round(100*sum(x>=45 for x in a)/len(a)),'%')
w=[r for r in rows if r['gender']=='female']; print('women',[r['name'] for r in w])
el=[r for r in rows if r['schools']]; print('elite among those with school data',round(100*sum(r['elite_school'] for r in el)/len(el)))
