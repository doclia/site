/* Réservé au lancement sur doclia.fr. Aucun identifiant. Aucune persistance. */
(() => {
  'use strict';
  const ici = new URL(location.href);
  if (ici.origin !== 'https://doclia.fr' || !['/', '/demain', '/eleves'].includes(ici.pathname)) return;
  const q = ici.searchParams;
  const unique = key => q.getAll(key).length === 1 ? q.get(key).toLowerCase() : '';
  const origine = unique('utm_source');
  const campagne = unique('utm_campaign');
  const supports = ['tiktok', 'instagram', 'facebook', 'youtube', 'linkedin'];
  const campagnes = ['demain', 'tu_reponds_ou', 'reformulation', 'tous_tes_cours'];
  const form = 'https://doclia.app/register/eleve';
  const choix = 'https://doclia.app/register';
  if (campagnes.includes(campagne) && supports.includes(origine)) {
    const routes = new Set([form, choix, 'https://doclia.fr/', 'https://doclia.fr/demain', 'https://doclia.fr/eleves']);
    const marquer = root => {
      root.querySelectorAll('a[href]').forEach(a => {
        const chemin = a.getAttribute('href');
        if (chemin.startsWith('#')) return;
        const url = new URL(chemin, ici);
        if (!routes.has(url.origin + url.pathname) || url.username || url.password || url.search) return;
        url.searchParams.set('utm_source', origine);
        url.searchParams.set('utm_campaign', campagne);
        a.href = url.href;
      });
    };
    marquer(document);
    document.querySelectorAll('template[id^="lecteur-demain-"],template#film-accueil').forEach(t => marquer(t.content));
  }

  // Un premier geste par catégorie et par affichage, y compris si le lecteur est rouvert.
  const vus = new Set();
  function noter(name, data = {}) {
    if (vus.has(name)) return;
    vus.add(name);
    if (typeof window.va === 'function') window.va('event', {name, data});
    else if (Array.isArray(window.vaq)) window.vaq.push(['event', {name, data}]);
  }
  function suivre(event) {
    if (event.defaultPrevented || (event.type === 'auxclick' && event.button !== 1)) return;
    const lien = event.target.closest('a[href]');
    if (!lien) return;
    const dest = new URL(lien.href, ici);
    if (dest.username || dest.password) return;
    if (ici.pathname === '/' && lien.matches('.rappel') && dest.origin === ici.origin && dest.pathname === '/demain') {
      noter('demain_rappel');
    } else if (dest.origin + dest.pathname === form) {
      const emplacement = lien.closest('header') ? 'menu' : lien.closest('footer') ? 'pied' :
        lien.closest('dialog') ? 'film' : lien.closest('.demain,.solo,.hero') ? 'haut' :
        lien.closest('#reformuler') ? 'reformuler' : lien.closest('#scanner') ? 'scanner' : 'bas';
      if (ici.pathname === '/demain') noter('demain_essai', {emplacement, film: vus.has('demain_film')});
      if (ici.pathname === '/eleves') noter('eleves_essai', {emplacement});
      if (ici.pathname === '/') noter('accueil_essai', {emplacement});
    }
  }
  document.addEventListener('click', suivre);
  document.addEventListener('auxclick', suivre);
  document.addEventListener('playing', event => {
    if (ici.pathname === '/demain' && event.target.matches('.film-demain video')) noter('demain_film');
  }, true);
})();
