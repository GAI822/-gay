import json, sys, time, urllib.parse, urllib.request, urllib.error
UA={"User-Agent":"research-script/1.0 (personal research)"}
ids=json.load(open('fathers.json')); res={}
for i in range(0,len(ids),150):
    vals=" ".join("wd:"+x for x in ids[i:i+150])
    q=f'SELECT ?f ?ol WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P106 ?o . ?o rdfs:label ?ol FILTER(LANG(?ol)="en") }}'
    for t in range(8):
        try:
            req=urllib.request.Request("https://query.wikidata.org/sparql",data=urllib.parse.urlencode({"query":q}).encode(),headers={**UA,"Accept":"application/sparql-results+json"})
            with urllib.request.urlopen(req,timeout=90) as r: B=json.load(r)["results"]["bindings"]; break
        except urllib.error.HTTPError as ex: time.sleep(int(ex.headers.get("retry-after") or 20)+3)
    for b in B: res.setdefault(b["f"]["value"].rsplit("/",1)[1],[]).append(b["ol"]["value"])
    time.sleep(2)
json.dump(res,open('father_occ.json','w'))
import collections as C
c=C.Counter(o for v in res.values() for o in set(v)); print(len(res)); print(c.most_common(20))
biz={'businessperson','entrepreneur','industrialist','banker','merchant','financier','investor','business executive','manufacturer','businessman'}
print('fathers with business occupation',sum(1 for v in res.values() if biz & set(v)))
