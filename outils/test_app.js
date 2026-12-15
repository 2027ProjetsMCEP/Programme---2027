// Test de toute l'appli (routes, sujets, questions, candidats, comparaisons, fiches, résumés) à 320 et 390 px de large.
// Depuis la racine du dépôt : python3 -m http.server 8790 & puis node outils/test_app.js (Playwright requis).
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const errs = []; let overflow = [];
  for (const w of [320, 390]) {
    const pg = await b.newPage({ viewport: { width: w, height: 800 } });
    pg.on('pageerror', e => errs.push(`${w} ${pg.url().split('#')[1]} : ${e.message}`));
    await pg.goto('http://localhost:8790/index.html'); await pg.waitForTimeout(800);
    // des sujets et des candidats choisis, comme le ferait quelqu'un
    await pg.evaluate(() => { localStorage.setItem('p27-sujets', JSON.stringify(['retraites', 'logement', 'etudes'])); localStorage.setItem('p27-comparer', JSON.stringify(['attal', 'melenchon', 'le-pen'])); });
    await pg.reload(); await pg.waitForTimeout(600);
    const routes = await pg.evaluate(() => {
      const r = ['', 'accueil', 'sujets', 'comparer', 'candidats', 'sondages', 'changements', 'voter', 'methode', 'sources', 'budget', 'kit-promesse', 'actu', 'videos'];
      DATA.themes.forEach(([k]) => { r.push('s-' + k, 'q-' + k + '-autres'); themeQs(k).forEach(([q]) => r.push('q-' + k + '-' + q)); });
      DATA.candidats.forEach(c => r.push('c-' + c.id));
      (DATA.kit || []).forEach(f => r.push('kit-' + f.id));
      return r;
    });
    for (const r of routes) {
      await pg.evaluate(h => { location.hash = h; }, r); await pg.waitForTimeout(50);
      const o = await pg.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      if (o > 1) overflow.push(`${w} #${r} +${o}px`);
    }
    // page de sujet en vue « par candidat », recherche, choix des candidats
    for (const [h, act] of [['s-retraites', 'document.querySelector(\'[data-rview="c"]\').click()'], ['sujets', 'const i = document.querySelector("#qsuj"); i.value = "retraite"; i.dispatchEvent(new Event("input", { bubbles: true }))'], ['comparer', 'document.querySelector(\'[data-act="cmpchoix"]\').click()']]) {
      await pg.evaluate(h => { location.hash = h; }, h); await pg.waitForTimeout(60);
      try { await pg.evaluate(act); } catch (e) { errs.push(`${w} ${h} : ${e.message}`); }
      await pg.waitForTimeout(60);
      const o = await pg.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      if (o > 1) overflow.push(`${w} #${h} (action) +${o}px`);
    }
    // comparaison : toutes les paires et quelques trios, sur tous les sujets
    const cmp = await pg.evaluate(() => { const out = []; const ids = DATA.candidats.map(c => c.id);
      for (const a of ids) for (const b of ids.slice(0, 6)) { if (a === b) continue; ui.cmpSel = [a, b, ids[(ids.indexOf(a) + 7) % ids.length]]; ui.cmpStep = 'vue'; ui.cmpAll = true; ui.cmpTh = 'tous'; try { screenComparer(); } catch (e) { out.push(a + '/' + b + ' ' + e.message); } }
      for (const [k] of DATA.themes) { ui.cmpTh = k; ui.cmpSel = ['melenchon', 'le-pen']; try { screenComparer(); } catch (e) { out.push(k + ' ' + e.message); } }
      ui.cmpStep = 'choix'; try { screenComparer(); } catch (e) { out.push('choix ' + e.message); }
      return out; });
    errs.push(...cmp.map(x => `${w} comparer ${x}`));
    // recherche : quelques mots
    const se = await pg.evaluate(() => { const out = []; for (const q of ['retraite', 'Parcoursup', 'smic', 'Mélenchon', 'procuration', 'premier tour', 'zzz', 'loyers']) { try { sujResults(q); } catch (e) { out.push(q + ' ' + e.message); } } return out; });
    errs.push(...se.map(x => `${w} recherche ${x}`));
    if (w === 390) {
      const sheets = await pg.evaluate(() => { const out = []; DATA.propositions.forEach(p => { try { moreHtml(p); } catch (e) { out.push(p.id + ' ' + e.message); } }); return out; });
      errs.push(...sheets.map(x => 'fiche ' + x));
      const st = await pg.evaluate(async () => { const out = []; const keys = ['semaine'].concat(DATA.themes.map(([k]) => 'th:' + k), (DATA.rubriques || []).map(([k]) => 'rb:' + k));
        for (const k of keys) { try { openStory(k); } catch (e) { out.push(k + ' ' + e.message); } closeStory(true); }
        return out; });
      errs.push(...st.map(x => 'résumé ' + x));
    }
    await pg.close();
  }
  console.log('débordements :', overflow.length ? overflow.join(' ; ') : 'aucun');
  console.log('erreurs :', errs.length ? '\n  ' + [...new Set(errs)].join('\n  ') : 'aucune');
  await b.close();
})();
