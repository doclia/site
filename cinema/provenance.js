/* Pages publiques de doclia.fr. Aucun identifiant. Aucune persistance. */
(() => {
  'use strict';
  const ici = new URL(location.href);
  const pages = document.currentScript.dataset.pages?.split(' ') || [];
  if (ici.origin !== 'https://doclia.fr' || !pages.includes(ici.pathname)) return;
  const q = ici.searchParams;
  const unique = key => q.getAll(key).length === 1 ? q.get(key).toLowerCase() : '';
  const origine = unique('utm_source');
  const campagne = unique('utm_campaign');
  const supports = ['tiktok', 'instagram', 'facebook', 'youtube', 'linkedin'];
  // Les liens de profil restent à l’accueil de /go. Certains navigateurs intégrés
  // suppriment l’ancre des Stories, le code de l’épisode permet de la retrouver.
  const campagnes = new Map([
    ['demain', ''], ['tu_reponds_ou', 'scanner'], ['reformulation', 'reformuler'],
    ['tous_tes_cours', 'classeurs'], ['profil', ''], ['le_scan', 'scanner'],
    ['avec_mes_mots', 'reformuler'], ['le_son_du_papier', 'ecouter'], ['une_chose_a_la_fois', 'agenda']
  ]);
  const choix = 'https://doclia.app/register';
  const form = choix + '/eleve';
  if (campagnes.has(campagne) && supports.includes(origine)) {
    const routes = new Set([choix, form, choix + '/aesh', choix + '/parent',
      ...pages.map(path => ici.origin + path)]);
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
    document.querySelectorAll('template').forEach(t => marquer(t.content));
    const exemple = campagnes.get(campagne);
    if (ici.pathname === '/go' && !ici.hash && exemple) {
      try { history.replaceState(null, '', '#' + exemple); }
      catch { location.replace('#' + exemple); }
    }
  }

  // Les autres rubriques relaient la provenance sans créer de nouveaux événements.
  if (!['/', '/demain', '/eleves', '/go'].includes(ici.pathname)) return;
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
      if (ici.pathname === '/go') {
        const demo = lien.closest('#exemple')?.dataset.exemple;
        const emplacement = ['scanner', 'reformuler', 'classeurs', 'ecouter', 'agenda', 'reviser'].includes(demo)
          ? demo : lien.closest('#projection') ? 'film' : lien.closest('.pitch') ? 'haut' : 'bas';
        noter('go_essai', {emplacement, film: vus.has('go_film')});
        return;
      }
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
    if (ici.pathname === '/go' && event.target.matches('#projection video')) noter('go_film');
  }, true);
})();
