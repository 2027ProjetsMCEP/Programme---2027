# Mettre à jour Programmes 2027 : règles et formats

Ce guide sert à toute mise à jour, à la main ou par la tâche planifiée du lundi.

## Règles éditoriales (non négociables)

- **Zéro fausse information.** Chaque phrase ajoutée est confirmée par une page que tu as ouverte (WebFetch), pas par un extrait de recherche. Un chiffre, une date ou un nom qui n'est pas dans la page ne va pas dans l'appli.
- **Guillemets « » seulement pour une citation mot pour mot**, vérifiée dans la page. WebFetch reformule souvent : en cas de doute, paraphrase sans guillemets.
- **Neutralité.** Même traitement pour tous les candidats, aucun qualificatif (« radical », « flou », « réaliste »…), aucune couleur de parti, aucune étiquette qui dirait si deux positions se ressemblent.
- **Sources, par ordre de préférence** : document du candidat (programme, site de campagne), sources officielles (Élysée, Gouvernement, Insee, Conseil constitutionnel, Assemblée, Sénat, service-public), puis presse reconnue (LCP, Public Sénat, Toute l'Europe, AFP reprise par Sud Radio, La Libre, Paris Match Belgique…). Franceinfo bloque la lecture automatique.
- **Sondages** : seulement dans l'onglet Sondages, chiffres tirés du rapport de l'institut (PDF), jamais d'un agrégateur.
- **Ton de l'appli** : tutoiement. Aucune donnée personnelle.

## Format de data.json

Écrire le fichier avec `json.dumps(d, ensure_ascii=False, indent=1) + "\n"`.

- `sources[id]` = `{t, p, d, type, u}` : titre, publication, date ISO, type (`officiel`, `donnees`, `presse`, `sondage`), adresse. Un identifiant ne change jamais.
- `propositions[]` = `{c, th, t, d, s, aj, fin, id, q?, k?, a?, plus?}`
  - `c` id du candidat, `th` thème, `t` titre court, `d` une phrase, `s` liste d'ids de sources, `aj` date d'ajout, `id` = `p` + (plus grand numéro + 1).
  - `fin` : `f` coût et financement annoncés, `c` chiffrée, `n` aucun chiffrage trouvé, `s` sans dépense directe. L'appli ne calcule jamais un coût elle-même.
  - `q` (facultatif) doit figurer dans `questions[themeRub[th]]`.
  - `a` (si chiffrée) = `{v, nature, per: an|total|nd, h}`.
  - `plus` = `{detail: [[phrase, id_source], …], maj: date}`.
- `candidats[]` : `statut` (`publie`, `partiel`, `nonpublie`), `statutTxt`, `docs`, `faits` (`[[phrase, id_source]]`), `verif` (date ISO de la dernière vérification réelle : ne la change que pour un candidat que tu as vraiment vérifié).
- `retires[]` : candidats qui ne se présentent plus. Pour retirer : `python3 outils/retirer_candidat.py data.json <id> '{"parti": "…", "d": "AAAA-MM-JJ", "txt": "…", "s": ["id_source"]}'`.
- `journal[]` : `python3 outils/journal.py` ajoute seul les propositions nouvelles et modifiées. À écrire à la main :
  - candidature, retrait, programme : `{aj, d, k: "cand", lab, c, txt, court, s}` ;
  - proposition retirée : `{aj, d, k: "suppr", c, id, t, txt: "Retirée de l'appli : <raison>. Ce n'est pas un changement de position du candidat.", s: []}` ;
  - correction de notre part : `python3 outils/journal.py --corr <id> "raison"`.
- `semaine` (écran « Cette semaine ») = `{d, titre: [3 lignes], ecrans: [{k, t, txt, c?, cl?, src}]}`. `{n}` dans le titre = propositions ajoutées dans les 7 jours avant `d`.
- `sondages[]` : un par institut, le plus récent en premier : `{id, inst, pour, terrain, d (publication), n, s, hyp, scores {id candidat: %}, hyps: [{hyp, scores, autres?}], autres?}`. Chaque hypothèse totalise environ 100. `duels` = seconds tours.
- `agenda[]` = `[date, texte, "vote"?]`, trié par date. `rappels` = date limite d'inscription et dates du fichier agenda.
- À chaque publication : `version` + 1, `maj` = date du jour, `const CACHE = "p27-vNN"` + 1 dans `sw.js`.

## Contrôles avant publication

1. `python3 outils/journal.py` puis `python3 outils/journal.py --check` : « aucune erreur ».
2. `node outils/build.js` : lire les alertes (⚠). Les alertes de fraîcheur disent ce qui a vieilli : « Cette semaine », agenda, sondages, vérifications.
3. `python3 -m http.server 8790 &` puis `NODE_PATH=/opt/node-tools/node_modules node outils/test_app.js` : « débordements : aucun » et « erreurs : aucune ».
