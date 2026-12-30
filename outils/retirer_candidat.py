"""Retire un candidat : fiche, propositions, références ; l'ajoute à « Ils ne sont plus candidats ».
Usage : python3 outils/retirer_candidat.py data.json <id du candidat> '{"parti": "...", "d": "AAAA-MM-JJ", "txt": "...", "s": ["id_source"]}'"""
import json, sys
F, CID, RET = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
d = json.load(open(F, encoding="utf-8"))
c = [x for x in d["candidats"] if x["id"] == CID][0]
for s in RET["s"]: assert s in d["sources"], s
gone = {p["id"] for p in d["propositions"] if p["c"] == CID}
d["candidats"] = [x for x in d["candidats"] if x["id"] != CID]
d["propositions"] = [p for p in d["propositions"] if p["c"] != CID]
RET = {"nom": c["nom"], "tri": c["tri"], "id": CID, **RET}
d.setdefault("retires", []).append(RET)
for p in d["presse"]:
    if CID in p.get("c", []): p["c"] = [x for x in p["c"] if x != CID]
for k, ax in d.get("reperes", {}).get("axes", {}).items():
    ax["rows"] = [r for r in ax["rows"] if r["c"] != CID]
for k, sj in d["sujets"].items():
    s4 = sj.get("story", {}).get("s4")
    if not s4: continue
    s4["ids"] = [i for i in s4["ids"] if i not in gone]
    for g in s4.get("groupes", []): g["c"] = [x for x in g["c"] if x != CID]
    s4["groupes"] = [g for g in s4.get("groupes", []) if g["c"]]
# sondages : le score reste, sous son nom, sans lien vers une fiche
for s in d["sondages"]:
    for h in [s] + s.get("hyps", []):
        if CID in h["scores"]:
            h.setdefault("autres", []).append([c["nom"], h["scores"].pop(CID)])
for row in d["duels"]["list"]: assert CID not in (row[0], row[2]), row
sem = d.get("semaine", {})
for e in sem.get("ecrans", []):
    if CID in e.get("c", []): e["c"] = [x for x in e["c"] if x != CID]
left = json.dumps({k: v for k, v in d.items() if k not in ("retires", "sources", "journal")}, ensure_ascii=False)
for pid in gone: assert f'"{pid}"' not in left, ("reste", pid)
assert f'"{CID}"' not in left, "référence restante"
json.dump(d, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(F, "a").write("\n")
print("retiré :", CID, len(gone), "propositions", sorted(gone))
