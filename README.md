# Programmes 2027

Une appli web, gratuite et sans compte, pour savoir ce que proposent les candidats à l'élection présidentielle de 2027, avec les sources.

- **Accueil** : trois portes d'entrée (découvrir par sujet, comparer 2 ou 3 candidats, découvrir le programme d'un candidat), les dernières nouveautés et d'où viennent les infos.
- **Sujets** : pour chaque sujet, la situation aujourd'hui avec des sources officielles, puis les questions clés et la réponse de chaque candidat. Recherche dans toute l'appli, et fil des propositions.
- **Comparer** : 2 ou 3 candidats côte à côte, question par question, sans étiquette qui dirait si leurs positions se ressemblent.
- **Candidats** : une fiche par candidat déclaré, ses propositions résumées en une phrase et reliées à leur source, et ce qui a changé.
- **Sondages** : en dernier onglet, expliqués avant les chiffres.
- **Ce qui a changé** : chaque proposition ajoutée, modifiée ou retirée, datée et sourcée, avec l'ancienne version à côté de la nouvelle.
- **Voter en 2027** : les dates du vote et les fiches pratiques (inscription, procuration…).

Chaque proposition porte un statut de chiffrage : coût et financement annoncés, chiffrée, aucun chiffrage trouvé, ou sans dépense directe.

## Principes

- Pas de consigne de vote, pas de note, pas de classement.
- Même présentation pour tous les candidats, ordre alphabétique ou tiré au sort de façon équilibrée.
- Aucune collecte de données personnelles, aucun compte.
- Aucun financement de partis ou de candidats.

## Fonctionnement

- `index.html` : l'appli.
- `data.json` : toutes les données (candidats, propositions, sources, actu, sondages). Une mise à jour ne modifie que ce fichier.
- `sw.js` et `manifest.webmanifest` : installation sur l'écran d'accueil et lecture hors connexion.

Chaque mise à jour est vérifiée source par source et testée avant publication. Les textes des propositions sont des résumés : le texte d'origine reste accessible par le lien vers la source.

## Signaler une erreur

Dans l'appli, chaque fiche se termine par un lien « Signale-la » qui ouvre un e-mail déjà rempli (proposition concernée, lien), adressé à signaler.programmes2027@gmail.com. Vous pouvez aussi ouvrir une « issue » sur ce dépôt en indiquant la proposition et, si possible, la source qui la corrige.

## Vérification des sources

Chaque lundi matin, une action GitHub (`.github/workflows/verif-sources.yml`) teste tous les liens de `data.json` avec `outils/verif_sources.mjs`. S'il y a des liens cassés, elle ouvre ou met à jour un ticket « Sources à corriger » (étiquette `sources`), avec pour chaque lien l'endroit où il est utilisé et, si elle existe, une copie archivée sur archive.org. Les sources ajoutées dans les 30 derniers jours sont aussi archivées.

## Mettre à jour

1. Modifier `data.json` (ou `outils/app_template.html` pour l'interface).
2. `python3 outils/journal.py` : ajoute à l'historique (« Ce qui a changé ») les propositions nouvelles ou modifiées par rapport à la version publiée. Il signale ce qu'il faut écrire à la main (candidature, retrait, proposition supprimée, avec la raison et la source). Une correction de notre part se déclare avec `--corr <id> "raison"`, pour ne pas la présenter comme un changement de position du candidat.
3. `node outils/build.js` reconstruit `index.html`.
4. `python3 -m http.server 8790 &` puis `node outils/test_app.js` : aucune erreur, aucun débordement à 320 et 390 px.
5. Changer le numéro de cache dans `sw.js` pour que les téléphones récupèrent la nouvelle version.

Les règles éditoriales et le format complet de `data.json` sont dans `outils/MAJ.md`. Chaque lundi, une tâche planifiée corrige les liens cassés, vérifie les annonces des candidats et publie la mise à jour si tous les contrôles passent ; sinon elle ne touche pas au site et explique pourquoi.
