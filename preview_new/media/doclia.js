/* Interaction locale de l’aperçu. Ni appel réseau, ni stockage. */
(() => {
  'use strict';

  const menu = document.querySelector('.mobile-nav');
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
  const closeOutside = (event) => {
    if (menu.open && !menu.contains(event.target)) menu.open = false;
  };
  document.addEventListener('click', closeOutside);
  document.addEventListener('focusin', closeOutside);
  menu.querySelector('nav').addEventListener('click', () => { menu.open = false; });
  window.matchMedia('(min-width:66.3125em)').addEventListener('change', () => { menu.open = false; });

  // Sans script, ces liens sont des ancres et toutes les étapes sont lisibles.
  function tabs(root) {
    const links = Array.from(root.querySelectorAll('a.step'));
    const panels = links.map(link => document.getElementById(link.hash.slice(1)));
    const list = links[0].parentElement;
    list.setAttribute('role', 'tablist');
    list.setAttribute('aria-label', 'Les étapes du cours');
    const mode = window.matchMedia('(min-width:53.1875em)');
    const compact = window.matchMedia('(max-width:19em)');
    function direction() {
      list.setAttribute('aria-orientation', compact.matches || mode.matches ? 'vertical' : 'horizontal');
    }
    direction();
    mode.addEventListener('change', direction);
    compact.addEventListener('change', direction);

    function show(n) {
      links.forEach((link, i) => {
        link.setAttribute('aria-selected', String(i === n));
        link.tabIndex = i === n ? 0 : -1;
        panels[i].hidden = i !== n;
      });
    }
    function select(n) {
      show(n);
      links[n].focus({preventScroll: true});
    }
    links.forEach((link, i) => {
      link.id = 'onglet-' + panels[i].id;
      link.setAttribute('role', 'tab');
      link.setAttribute('aria-controls', panels[i].id);
      panels[i].setAttribute('role', 'tabpanel');
      panels[i].setAttribute('aria-labelledby', link.id);
      panels[i].tabIndex = 0;
      link.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        select(i);
      });
      link.addEventListener('keydown', event => {
        const last = links.length - 1;
        const to = { ArrowRight: (i+1) % links.length, ArrowLeft: (i+last) % links.length,
          Home: 0, End: last, ' ': i };
        if (list.getAttribute('aria-orientation') === 'vertical') {
          to.ArrowDown = to.ArrowRight;
          to.ArrowUp = to.ArrowLeft;
        }
        if (!Object.hasOwn(to, event.key)) return;
        event.preventDefault();
        select(to[event.key]);
      });
    });
    const byHash = () => links.findIndex(link => link.hash === location.hash);
    show(Math.max(0, byHash()));
    window.addEventListener('hashchange', () => { if (byHash() >= 0) show(byHash()); });
  }
  document.querySelectorAll('[data-tour]').forEach(tabs);

  // Le cadre créé par zoom.js doit pouvoir défiler au clavier sur petit écran.
  document.addEventListener('DOMContentLoaded', () => {
    const frame = document.querySelector('.zoom-dialog__cadre');
    if (frame) frame.tabIndex = 0;
  });

  document.querySelectorAll('[data-print]').forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => window.print());
  });

  const field = document.getElementById('lecon');
  if (field) {
    const reset = document.querySelector('[data-reset]');
    reset.hidden = false;
    reset.addEventListener('click', () => {
      field.value = field.defaultValue;
      field.focus();
      field.setSelectionRange(field.value.length, field.value.length);
    });
    window.addEventListener('pagehide', () => { field.value = field.defaultValue; });
  }

  // Sans script, chaque chapitre reste un lien vers le passage du film.
  const film = document.getElementById('lecteur');
  if (film) {
    document.querySelectorAll('[data-cue]').forEach(link => {
      link.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        film.focus({preventScroll: true});
        film.scrollIntoView({block: 'center'});
        film.currentTime = Number(link.dataset.cue);
        film.play().catch(() => {
          // En cas de refus de lecture, laisser les commandes natives accessibles.
          film.focus();
        });
      });
    });
  }
})();
