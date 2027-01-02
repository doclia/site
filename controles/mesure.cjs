// Exécuter le vrai script Vercel dans un client isolé et intercepter les envois.
// Usage : node controles/mesure.cjs /chemin/vers/le/script.js
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const mesure = fs.readFileSync(path.join(__dirname, "../media/mesure.js"), "utf8");
const vercel = fs.readFileSync(process.argv[2], "utf8");
const campagneDemain = fs.readFileSync(path.join(__dirname, "../cinema/provenance.js"), "utf8");
const pageGo = fs.readFileSync(path.join(__dirname, "../go.html"), "utf8");
const pages = pageGo.match(/<script src="\/cinema\/provenance\.js[^"]*" data-pages="([^"]+)"/)[1];
const plan = fs.readFileSync(path.join(__dirname, "../sitemap.xml"), "utf8");
const urls = Array.from(plan.matchAll(/<loc>(.*?)<\/loc>/g), m => m[1]);
assert.deepEqual(pages.split(" "), urls.map(url => new URL(url).pathname));
async function visite(href, referrer, exercice = null) {
  const handlers = {};
  const anchor = href => ({href, getAttribute: name => name === "href" ? href : null});
  const rappel = anchor("https://doclia.fr/demain");
  const essai = anchor("https://doclia.app/register/eleve");
  const calls = [];
  const location = new URL(href);
  const document = {
    querySelector: () => null,
    addEventListener(type, cb) { handlers[type] = event => cb({...event, type}); },
    currentScript: {src: new URL("/_vercel/insights/script.js", location).href, dataset: {}},
    querySelectorAll: sel => sel === 'a[href]' ? [rappel, essai] : [], referrer,
  };
  Object.defineProperty(document, "cookie", {set() { throw new Error("Écriture d’un cookie"); }});
  const ctx = vm.createContext({
    document, location, URL, URLSearchParams, history: {
      pushState() {},
      replaceState(_, __, url) { location.href = new URL(url, location).href; }
    },
    navigator: {userAgent: "Client de vérification hors réseau"},
    localStorage: {getItem: () => null}, addEventListener() {},
    fetch(url, req) {
      calls.push({url, method: req.method, body: JSON.parse(req.body)});
      return Promise.resolve({ok: true});
    }
  });
  ctx.window = ctx;
  vm.runInContext(mesure, ctx, {timeout: 1000});
  vm.runInContext(vercel, ctx, {timeout: 1000});
  if (exercice) {
    document.currentScript = {dataset: {pages}};
    vm.runInContext(campagneDemain, ctx, {timeout: 1000});
    exercice(handlers, rappel, essai, location);
  }
  await new Promise(resolve => setImmediate(resolve));
  return calls;
}

(async () => {
  const ref = "https://www.facebook.com/";
  const origin = "https://doclia.fr/";
  const campaign = "?utm_source=groupe&utm_medium=social&utm_campaign=film";
  const url = origin + "demo" + campaign;
  const [view, ...rest] = await visite(url + "&t=secret&utm_term=nom%40exemple.fr&fbclid=id#video", ref);
  assert.equal(rest.length, 0);
  assert.equal(view.url, "/_vercel/insights/view");
  assert.equal(view.method, "POST");
  assert.equal(view.body.o, url);
  assert.equal(view.body.r, ref);
  assert(!JSON.stringify(view).includes("secret"));
  const [internal] = await visite(origin + "aesh#video", origin);
  assert.equal(internal.body.o, origin + "aesh");
  assert(!internal.body.r);
  const qr = origin + "?utm_source=ergo&utm_medium=pdf&utm_campaign=ergo";
  const [pdf] = await visite(qr, "");
  assert.equal(pdf.body.o, qr);
  assert.deepEqual(await visite("https://exemple.vercel.app/", ref), []);
  // Répétition de la campagne hors réseau, y compris les clics sur des icônes dans le lien.
  const slug = origin + "demain";
  const landing = slug + "?utm_source=tiktok&utm_medium=social&utm_campaign=demain&utm_content=profil";
  const params = new URL(landing).search;
  const register = "https://doclia.app/register/eleve";
  const tags = "?utm_source=tiktok&utm_campaign=demain";
  await visite(origin + params + "&ticket=secret&fbclid=123#contenu", "", (_, link, essai) => {
    assert.equal(link.href, slug + tags);
    assert.equal(essai.href, register + tags);
  });
  const go = origin + "go";
  const parcours = {demain: "", tu_reponds_ou: "#scanner", reformulation: "#reformuler",
    tous_tes_cours: "#classeurs", profil: "", le_scan: "#scanner", avec_mes_mots: "#reformuler",
    le_son_du_papier: "#ecouter", une_chose_a_la_fois: "#agenda"};
  for (const support of ["instagram", "facebook", "tiktok", "linkedin", "youtube"]) {
    for (const [nom, scene] of Object.entries(parcours)) {
      const duo = "?utm_source=" + support + "&utm_campaign=" + nom;
      for (const page of urls) {
        await visite(page + duo, ref, (handlers, link, essai, loc) => {
          assert.equal(link.href, slug + duo);
          assert.equal(essai.href, register + duo);
          assert.equal(loc.hash, page === go ? scene : "");
          if (![origin, slug, origin + "eleves", go].includes(page)) assert.deepEqual(handlers, {});
        });
      }
    }
  }
  await visite(go + "?utm_source=instagram&utm_campaign=avec_mes_mots#classeurs", ref,
    (_, link, essai, loc) => assert.equal(loc.hash, "#classeurs"));
  for (const q of ["?utm_source=prenom&utm_content=personne&code=123", "?utm_campaign=demain",
                   "?utm_source=tiktok&utm_campaign=test", tags + "&utm_campaign=demain",
                   tags + "&utm_source=linkedin", "?utm_source=exemple&utm_campaign=demain"]) {
    for (const page of [origin, go, origin + "demo", origin + "tarifs"]) await visite(page + q, "", (_, link, essai, loc) => {
      assert.equal(link.href, slug);
      assert.equal(essai.href, register);
      assert.equal(loc.hash, "");
    });
  }
  const lien = (href, parent) => ({
    target: {closest: () => ({href, pathname: new URL(href).pathname,
      closest: el => el.split(",").includes(parent) ? {dataset: {exemple: "reformuler"}} : null,
      matches: el => parent === el})}
  });
  const gestes = ({click, auxclick, playing}) => {
    click(lien("https://doclia.app/login", "header"));
    click({...lien(register, "footer"), defaultPrevented: true});
    auxclick({...lien(register, "header"), button: 2});
    const play = {target: {matches: el => el === ".film-demain video"}};
    playing(play);
    playing(play);
    click(lien(register + tags, "dialog"));
    click(lien(register, ".demain"));
  };
  const events = await visite(landing + "&token=secret#ancre", ref, gestes);
  assert.deepEqual(events.map(req => req.body.en), [undefined, "demain_film", "demain_essai"]);
  assert.deepEqual(events[2].body.ed, {emplacement: "film", film: true});
  for (const req of events.slice(1)) {
    assert.equal(req.url, "/_vercel/insights/event");
    assert.equal(req.body.o, landing);
    assert(!JSON.stringify(req).includes("secret"));
  }
  const accueil = await visite(origin, "", ({click}) => {
    click(lien(register, ".hero"));
    click(lien(slug, ".rappel"));
  });
  assert.deepEqual(accueil.map(req => req.body.en), [undefined, "accueil_essai", "demain_rappel"]);
  const eleves = await visite(origin + "eleves" + tags, ref, ({click}, _, essai) => {
    click(lien(essai.href, "#scanner"));
  });
  assert.equal(eleves[1].body.en, "eleves_essai");
  assert.deepEqual(eleves[1].body.ed, {emplacement: "scanner"});
  const direct = await visite(slug, "", ({auxclick}) => auxclick({...lien(register, ".demain"), button: 1}));
  assert.deepEqual(direct[1].body.ed, {emplacement: "haut", film: false});
  const story = "?utm_source=instagram&utm_campaign=avec_mes_mots";
  const results = await visite(go + story + "&igsh=exclu#reformuler", ref, ({click, playing}, _, essai) => {
    assert.equal(essai.href, register + story);
    const play = {target: {matches: el => el === "#projection video"}};
    playing(play); playing(play);
    click(lien(essai.href, "#exemple"));
    click(lien(essai.href, "#projection"));
  });
  assert.deepEqual(results.map(req => req.body.en), [undefined, "go_film", "go_essai"]);
  for (const req of results) assert.equal(req.body.o, go + story);
  assert.deepEqual(results[2].body.ed, {emplacement: "reformuler", film: true});
  for (const uri of [origin + "preview_solo/demain", origin + "archive__01", origin + "confirmer",
                     origin + "404", "https://exemple.vercel.app/demain", "https://exemple.vercel.app/go"]) {
    await visite(uri + story, "", (handlers, link, essai) => {
      assert.deepEqual(handlers, {});
      assert.equal(link.href, slug);
      assert.equal(essai.href, register);
    });
  }
  console.log("Campagne Demain simulée · rappel, lecture et clic vers l’essai, sans doublons ni cookie");
  console.log(`Profils et Stories · 5 sources × 9 campagnes × ${urls.length} pages, ancre et clic vers l’essai vérifiés`);
  console.log("Vercel hors réseau · visite, provenance, paramètres de campagne, QR code et exclusions vérifiés");
})().catch(err => { console.error(err); process.exitCode = 1; });
