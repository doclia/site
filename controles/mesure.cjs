// Exécuter le vrai script Vercel dans un client isolé et intercepter les envois.
// Usage : node controles/mesure.cjs /chemin/vers/le/script.js
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const mesure = fs.readFileSync(path.join(__dirname, "../media/mesure.js"), "utf8");
const vercel = fs.readFileSync(process.argv[2], "utf8");
async function visite(href, referrer) {
  const calls = [];
  const location = new URL(href);
  const document = {
    currentScript: {src: new URL("/_vercel/insights/script.js", location).href, dataset: {}},
    querySelectorAll: () => [], referrer,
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
  console.log("Vercel hors réseau · visite, provenance, paramètres de campagne, QR code et exclusions vérifiés");
})().catch(err => { console.error(err); process.exitCode = 1; });
