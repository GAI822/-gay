import csv, json, sys, time, urllib.request, urllib.error, os
UA = {"User-Agent": "research-script/1.0 (personal research)"}
KEEP = ["P569","P570","P21","P27","P19","P69","P512","P106","P2218","P22","P25","P1971","P140","P39"]
rows = list(csv.DictReader(open(sys.argv[1]))); rows.sort(key=lambda r: -int(r["s"]))
seen=set(); rows=[r for r in rows if not (r["p"] in seen or seen.add(r["p"]))]
ids = [r["p"].rsplit("/",1)[1] for r in rows[:int(sys.argv[3])]]
out = sys.argv[2]; data = json.load(open(out)) if os.path.exists(out) else {}
for n, q in enumerate(ids):
    if q in data: continue
    for t in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"https://www.wikidata.org/wiki/Special:EntityData/{q}.json", headers=UA), timeout=60) as r:
                e = json.load(r)["entities"]; e = e.get(q) or next(iter(e.values())); break
        except urllib.error.HTTPError as ex:
            time.sleep(int(ex.headers.get("retry-after", 20)) + 2)
        except Exception: time.sleep(10)
    else: continue
    data[q] = {"label": e.get("labels",{}).get("en",{}).get("value") or e.get("labels",{}).get("ja",{}).get("value"),
               "ja": e.get("labels",{}).get("ja",{}).get("value"),
               "enwiki": e.get("sitelinks",{}).get("enwiki",{}).get("title"),
               "sl": len(e.get("sitelinks",{})),
               "claims": {p: [c["mainsnak"].get("datavalue",{}).get("value") for c in e.get("claims",{}).get(p,[])] for p in KEEP}}
    if n % 50 == 0:
        json.dump(data, open(out,"w")); print(n, len(data), flush=True)
    time.sleep(0.3)
json.dump(data, open(out,"w")); print("done", len(data))
