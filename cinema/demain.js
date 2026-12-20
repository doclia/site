/* L'exemple du film reste lisible sans script. Un geste volontaire déclenche chaque vidéo. */
(() => {
  'use strict';
  const page = document.querySelector('.p-demain');
  if (!page) return;
  const by = selector => page.querySelector(selector);
  const scene = by('.scene');
  const clip = by('[data-plan]');
  const reveal = by('.geste');
  const status = by('.scene [role=status]');
  const doc = by('.transforme');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  function fixed() {
    const network = navigator.connection;
    return reduced.matches || network?.saveData || /2g/.test(network?.effectiveType || '');
  }
  const ordinary = e => !e.defaultPrevented && e.button === 0 &&
    !(e.ctrlKey || e.metaKey || e.shiftKey || e.altKey);
  let ready = false, started = false, timer;
  function showDocument() {
    if (ready) return;
    ready = true;
    clearTimeout(timer);
    clip.pause();
    clip.hidden = true;
    clip.removeAttribute('src');
    clip.load();
    doc.hidden = false;
    reveal.textContent = 'Voir le classeur';
    status.textContent = 'Le cours sur Victor Hugo est ouvert, avec la réponse écrite sous la question.';
  }
  function label() {
    if (started) return;
    reveal.querySelector('span').textContent = fixed() ? 'Voir le cours' : 'Déplier la feuille · 4 s';
  }
  label();
  reduced.addEventListener?.('change', () => {
    if (started && reduced.matches) showDocument();
    else label();
  });
  reveal.addEventListener('click', event => {
    if (started || !ordinary(event)) return;
    event.preventDefault();
    started = true;
    if (fixed()) return showDocument();
    reveal.textContent = 'Voir le classeur';
    clip.muted = true;
    clip.addEventListener('ended', showDocument, {once:true});
    clip.addEventListener('error', showDocument, {once:true});
    clip.addEventListener('playing', () => {
      if (!ready) clip.hidden = false;
    }, {once:true});
    status.textContent = 'L’avion se déplie sur la table.';
    timer = setTimeout(showDocument, 10500);
    clip.src = clip.dataset.plan;
    clip.play().catch(showDocument);
  });

  // Deux gestes sur le même document. Le troisième lien accède directement au classeur.
  const nav = by('.chapitres');
  const links = Array.from(nav.querySelectorAll('a'));
  const passages = Array.from(page.querySelectorAll('.passage'));
  const classLink = links[2];
  function display(hash, align = false) {
    const step = hash === '#reformuler' ? hash : '#scanner';
    links.forEach((a,i) => {
      if (a.hash === step) a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
      if (i < 2) a.setAttribute('aria-controls', a.hash.slice(1));
    });
    passages.forEach(el => { el.hidden = '#' + el.id !== step; });
    if (hash === '#classeurs' && started && !ready) showDocument();
    if (align && ['#reformuler','#scanner','#classeurs'].includes(hash)) {
      requestAnimationFrame(() => (hash === classLink.hash ? by(hash) : nav).scrollIntoView({block:'start'}));
    }
  }
  display(location.hash, true);
  links.slice(0,2).forEach(a => a.addEventListener('click',e => {
    if (!ordinary(e)) return;
    e.preventDefault();
    if (location.hash !== a.hash) history.pushState(null, '', a.hash);
    display(a.hash);
    if (nav.getBoundingClientRect().top < by('.top').offsetHeight) nav.scrollIntoView({block:'start'});
  }));
  window.addEventListener('hashchange', () => display(location.hash, true));
  window.addEventListener('popstate', () => display(location.hash));

  if (typeof HTMLDialogElement !== 'function') return;
  page.querySelectorAll('a[data-demain]').forEach(a => {
    a.setAttribute('aria-haspopup','dialog');
    a.addEventListener('click', e => {
      if (!ordinary(e)) return;
      const template = document.getElementById('lecteur-demain-' + a.dataset.demain);
      if (!template || by('dialog[open]')) return;
      const modal = template.content.querySelector('dialog').cloneNode(true);
      const film = modal.querySelector('video');
      e.preventDefault();
      if (started && !ready) showDocument();
      modal.querySelector('button').addEventListener('click',()=>modal.close());
      modal.addEventListener('click',evt=>{ if (evt.target === modal) modal.close(); });
      modal.addEventListener('close',()=>{
        film.pause();
        film.removeAttribute('src');
        film.load();
        modal.remove();
        const current = Array.from(page.querySelectorAll('a[data-demain]')).find(el=>el.getClientRects().length);
        (current || a).focus({preventScroll:true});
      }, {once:true});
      document.body.append(modal);
      modal.showModal();
      film.play().catch(()=>{ if (modal.open) film.focus(); });
    });
  });
})();
