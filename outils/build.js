// Reconstruit index.html à partir du gabarit et de data.json : node outils/build.js (depuis la racine du dépôt)
const fs = require("fs");
const t = fs.readFileSync("outils/app_template.html", "utf8");
const d = JSON.parse(fs.readFileSync("data.json", "utf8"));
fs.writeFileSync("index.html", t.replace("__SEED__", () => JSON.stringify(d).replace(/</g, "\\u003c")));
console.log("index.html :", fs.statSync("index.html").size, "octets ;", d.candidats.length, "candidats,", d.propositions.length, "propositions");
// Stories : l'écran « candidats » rédigé à la main n'est montré que s'il couvre exactement les propositions du sujet
for (const [k, S] of Object.entries(d.sujets || {})) {
  const s4 = S.story && S.story.s4; if (!s4) continue;
  const now = d.propositions.filter(p => p.th === k).map(p => p.id).sort(), was = (s4.ids || []).slice().sort();
  if (now.join() !== was.join()) console.log(`⚠ Story « ${k} » : les propositions ont changé (${now.filter(x => !was.includes(x)).join(", ") || "-"} en plus, ${was.filter(x => !now.includes(x)).join(", ") || "-"} en moins). L'appli montre des exemples au hasard tant que l'écran n'est pas revu.`);
}
// Fraîcheur : ce qui vieillit seul et doit être revu à la main
{
  const today = new Date().toISOString().slice(0, 10), age = x => Math.round((Date.parse(today) - Date.parse(x)) / 864e5);
  if (d.semaine && age(d.semaine.d) > 7) console.log(`⚠ « Cette semaine » date du ${d.semaine.d} (${age(d.semaine.d)} jours) : à refaire.`);
  const past = (d.agenda || []).filter(a => a[0].length === 10 ? a[0] < today : a[0] < today.slice(0, 7));
  if (past.length) console.log(`⚠ Agenda : ${past.length} date(s) passée(s) à retirer ou à mettre à jour : ${past.map(a => a[0]).join(", ")}`);
  const s0 = (d.sondages || [])[0]; if (s0 && age(s0.d) > 21) console.log(`⚠ Sondages : le plus récent (${s0.id}) date du ${s0.d}, il y a ${age(s0.d)} jours.`);
  const old = d.candidats.filter(c => !c.verif || age(c.verif) > 14);
  if (old.length) console.log(`⚠ Vérification : ${old.length} candidat(s) non vérifié(s) depuis plus de 14 jours : ${old.map(c => c.id).join(", ")}`);
  if (d.rappels && d.rappels.inscription < today) console.log("⚠ Rappel d'inscription : la date limite est passée, le bandeau n'est plus affiché.");
}
