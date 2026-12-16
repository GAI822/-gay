import json, sys, time, urllib.parse, urllib.request, urllib.error
UA = {"User-Agent": "research-script/1.0 (personal research)"}
def run(q):
    for t in range(8):
        try:
            req = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(),
                                         headers={**UA, "Accept": "application/sparql-results+json"})
            with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)["results"]["bindings"]
        except urllib.error.HTTPError as ex:
            time.sleep(int(ex.headers.get("retry-after") or 20) + 3)
        except Exception: time.sleep(15)
    raise SystemExit("fail")
mode, inp, out = sys.argv[1:4]
ids = json.load(open(inp)); res = {}
for i in range(0, len(ids), 200):
    vals = " ".join("wd:" + x for x in ids[i:i+200])
    if mode == "labels":
        q = f'SELECT ?x ?l WHERE {{ VALUES ?x {{ {vals} }} ?x rdfs:label ?l FILTER(LANG(?l)="en") }}'
        for b in run(q): res[b["x"]["value"].rsplit("/",1)[1]] = b["l"]["value"]
    else:
        q = f'SELECT ?p ?org ?inc WHERE {{ VALUES ?p {{ {vals} }} ?org wdt:P112 ?p . OPTIONAL {{ ?org wdt:P571 ?inc }} }}'
        for b in run(q):
            res.setdefault(b["p"]["value"].rsplit("/",1)[1], []).append([b["org"]["value"].rsplit("/",1)[1], b.get("inc",{}).get("value")])
    time.sleep(2)
json.dump(res, open(out, "w")); print(mode, len(res))
