// Exécuter le vrai script Vercel dans un client isolé et intercepter les envois.
// Usage : node controles/mesure.cjs /chemin/vers/le/script.js
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const mesure = fs.readFileSync(path.join(__dirname, "../media/mesure.js"), "utf8");
const vercel = fs.readFileSync(process.argv[2], "utf8");
const campagneDemain = fs.readFileSync(path.join(__dirname, "../cinema/provenance.js"), "utf8");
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
    document, location, URL, URLSearchParams, history: {pushState() {}},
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
    vm.runInContext(campagneDemain, ctx, {timeout: 1000});
    exercice(handlers, rappel, essai);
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
  for (const support of ["instagram", "facebook", "tiktok", "linkedin", "youtube"]) {
    for (const nom of ["demain", "tu_reponds_ou", "reformulation", "tous_tes_cours"]) {
      const duo = "?utm_source=" + support + "&utm_campaign=" + nom;
      await visite(slug + duo, ref, (_, link, essai) => assert.equal(essai.href, register + duo));
    }
  }
  for (const q of ["?utm_source=prenom&utm_content=personne&code=123", "?utm_campaign=demain",
                   "?utm_source=tiktok&utm_campaign=test", tags + "&utm_campaign=demain",
                   tags + "&utm_source=linkedin", "?utm_source=exemple&utm_campaign=demain"]) {
    await visite(origin + q, "", (_, link, essai) => {
      assert.equal(link.href, slug);
      assert.equal(essai.href, register);
    });
  }
  const lien = (href, parent) => ({
    target: {closest: () => ({href, pathname: new URL(href).pathname,
      closest: el => el.split(",").includes(parent), matches: el => parent === el})}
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
  for (const uri of [origin + "preview_solo/demain", origin + "aesh", "https://exemple.vercel.app/demain"]) {
    await visite(uri, "", handlers => assert.deepEqual(handlers, {}));
  }
  console.log("Campagne Demain simulée · rappel, lecture et clic vers l’essai, sans doublons ni cookie");
  console.log("Vercel hors réseau · visite, provenance, paramètres de campagne, QR code et exclusions vérifiés");
})().catch(err => { console.error(err); process.exitCode = 1; });
