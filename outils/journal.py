#!/usr/bin/env python3
"""Historique des propositions (clé « journal » de data.json).

À lancer à chaque mise à jour du contenu, avant node outils/build.js :

    python3 outils/journal.py            # compare data.json à la version publiée (git HEAD)
    python3 outils/journal.py --ref <commit>
    python3 outils/journal.py --check    # vérifie seulement le journal existant

Ajoute automatiquement, datées :
  - les nouvelles propositions (k = "nouv") ;
  - les propositions dont le titre a changé (k = "modif", avec l'ancienne et la nouvelle version) ;
  - les chiffrages ajoutés ou modifiés (a0 / a1 sur l'entrée).
Une modification qui corrige une erreur de l'appli, et non un changement du candidat, se déclare ainsi :
    python3 outils/journal.py --corr p064 "Le nombre de 7 millions de personnes a été retiré, faute de source."

Les propositions supprimées et les changements de candidature (déclaration, programme publié, retrait)
ne sont pas ajoutés seuls : le script les signale, et on les écrit à la main avec leur source
(k = "cand" ou "suppr", champ « txt »), parce qu'il faut en donner la raison.

Champs d'une entrée : aj (date de mise en ligne dans l'appli), d (date de l'annonce, d'après les sources),
k, c (candidat), id (proposition), t (titre d'une nouvelle proposition), avant / apres (titres),
a0 / a1 (chiffrages avant / après), lab et txt (entrées écrites à la main), s (sources).
"""
import json, subprocess, sys

DATA = "data.json"


def load_ref(ref):
    out = subprocess.run(["git", "show", f"{ref}:data.json"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def full(d):
    return isinstance(d, str) and len(d) == 10


def date_of(src_ids, S, pick, fallback):
    ds = [S[s]["d"] for s in src_ids if s in S and full(S[s].get("d"))]
    return pick(ds) if ds else fallback


def check(D):
    S, P = D["sources"], {p["id"] for p in D["propositions"]}
    C = {c["id"] for c in D["candidats"]} | {r.get("id") or r["nom"] for r in D.get("retires", [])}
    errs = []
    for i, e in enumerate(D.get("journal", [])):
        where = f"journal[{i}] {e.get('k')} {e.get('id') or e.get('c')}"
        for f in ("aj", "d", "k", "c") + (("s",) if e.get("k") != "suppr" else ()):
            if not e.get(f): errs.append(f"{where} : champ « {f} » manquant")
        if e.get("k") not in ("nouv", "modif", "corr", "cand", "suppr"): errs.append(f"{where} : type inconnu")
        gone = {r.get("id") for r in D.get("retires", [])}
        if e.get("k") in ("nouv", "modif", "corr") and e.get("id") not in P and e.get("c") not in gone: errs.append(f"{where} : proposition absente des données")
        if e.get("k") in ("modif", "corr") and not (e.get("avant") and e.get("apres")): errs.append(f"{where} : avant / après manquants")
        if e.get("k") in ("cand", "suppr", "corr") and not e.get("txt"): errs.append(f"{where} : texte manquant")
        if e.get("k") == "suppr" and not e.get("t"): errs.append(f"{where} : titre de la proposition retirée manquant")
        if e.get("c") not in C: errs.append(f"{where} : candidat inconnu")
        errs += [f"{where} : source inconnue {s}" for s in e.get("s", []) if s not in S]
    return errs


def main(argv):
    D = json.load(open(DATA, encoding="utf-8"))
    J = D.setdefault("journal", [])
    if "--check" in argv:
        errs = check(D)
        print("journal :", len(J), "entrées ;", "aucune erreur" if not errs else "\n  " + "\n  ".join(errs))
        return 1 if errs else 0
    if "--corr" in argv:
        i = argv.index("--corr"); pid, txt = argv[i + 1], argv[i + 2]
        hits = [e for e in J if e.get("id") == pid and e["k"] == "modif"]
        if not hits: print("aucune modification de", pid, "dans le journal"); return 1
        hits[-1]["k"] = "corr"; hits[-1]["txt"] = txt
        open(DATA, "w", encoding="utf-8").write(json.dumps(D, ensure_ascii=False, indent=1) + "\n")
        print("correction notée pour", pid); return 0
    ref = argv[argv.index("--ref") + 1] if "--ref" in argv else "HEAD"
    O = load_ref(ref)
    S, aj = D["sources"], D["maj"]
    old = {p["id"]: p for p in O["propositions"]}
    seen = {(e["k"], e.get("id"), e.get("apres") or e.get("t")) for e in J}
    added = []
    for p in D["propositions"]:
        q = old.get(p["id"])
        a1 = p.get("a")
        if q is None:
            e = {"aj": aj, "d": date_of(p["s"], S, min, aj), "k": "nouv", "c": p["c"], "id": p["id"], "t": p["t"], "s": p["s"][:3]}
            if a1: e["a1"] = a1
        else:
            a0 = q.get("a")
            t_changed = q["t"] != p["t"]
            a_changed = (a0 or {}).get("v") != (a1 or {}).get("v") and a1 is not None
            if not (t_changed or a_changed): continue
            new_src = [s for s in p["s"] if s not in q["s"]] or p["s"][:1]
            e = {"aj": aj, "d": date_of(new_src, S, max, aj), "k": "modif", "c": p["c"], "id": p["id"],
                 "avant": q["t"], "apres": p["t"], "s": new_src[:3]}
            if a_changed:
                e["a1"] = a1
                if a0: e["a0"] = a0
        key = (e["k"], e.get("id"), e.get("apres") or e.get("t"))
        if key in seen: continue
        J.append(e); seen.add(key); added.append(e)
    J.sort(key=lambda e: (e["aj"], e["d"]), reverse=True)
    open(DATA, "w", encoding="utf-8").write(json.dumps(D, ensure_ascii=False, indent=1) + "\n")
    print(f"journal : {len(added)} entrée(s) ajoutée(s) par rapport à {ref}")
    for e in added: print("  +", e["k"], e["id"], e.get("t") or e.get("apres"))
    gone = [i for i in old if i not in {p["id"] for p in D["propositions"]}]
    oc, nc = {c["id"] for c in O["candidats"]}, {c["id"] for c in D["candidats"]}
    ost = {c["id"]: c["statut"] for c in O["candidats"]}
    todo = [f"proposition supprimée : {i} ({old[i]['c']}) « {old[i]['t']} »" for i in gone]
    todo += [f"nouveau candidat : {c}" for c in nc - oc] + [f"candidat retiré : {c}" for c in oc - nc]
    todo += [f"statut changé : {c['id']} {ost[c['id']]} → {c['statut']}" for c in D["candidats"] if c["id"] in ost and ost[c["id"]] != c["statut"]]
    if todo:
        print("À écrire à la main dans le journal (k = « cand » ou « suppr », avec txt et sources), si ce n'est pas déjà fait :")
        for t in todo: print("  -", t)
    errs = check(D)
    if errs: print("Erreurs :\n  " + "\n  ".join(errs)); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
