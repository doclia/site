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
    const choices = root.hasAttribute('data-choices');
    const links = Array.from(root.querySelectorAll('a.step'));
    const panels = links.map(link => document.getElementById(link.hash.slice(1)));
    const list = links[0].parentElement;
    list.setAttribute('role', 'tablist');
    list.setAttribute('aria-label', choices ? 'Choisir un profil' : 'Les étapes du cours');
    const mode = window.matchMedia('(min-width:53.1875em)');
    const compact = window.matchMedia('(max-width:19em)');
    function direction() {
      list.setAttribute('aria-orientation', compact.matches || (!choices && mode.matches) ? 'vertical' : 'horizontal');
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
      if (choices) history.replaceState(null, '', links[n].hash);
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
  document.querySelectorAll('[data-tour], [data-choices]').forEach(tabs);

  document.querySelectorAll('[data-print]').forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => window.print());
  });

  const lab = document.querySelector('[data-lab]');
  if (!lab) return;
  const screens = lab.querySelectorAll('[data-screen]');
  const steps = lab.querySelectorAll('.progress li');
  const field = lab.querySelector('#lecon');
  const answer = lab.querySelector('[data-answer]');

  function go(n, focus = true) {
    if (n === 2) answer.textContent = field.value.trim() || 'Page vide. Tu peux revenir la compléter.';
    screens.forEach((screen, i) => {
      screen.hidden = i !== n;
      if (i === n) steps[i].setAttribute('aria-current', 'step');
      else steps[i].removeAttribute('aria-current');
      steps[i].classList.toggle('done', i < n);
    });
    if (focus) {
      screens[n].focus({preventScroll:true});
      lab.scrollIntoView({block:'start'});
    }
  }
  function reset(focus) {
    field.value = field.defaultValue;
    answer.textContent = '';
    go(0, focus);
  }
  lab.querySelectorAll('[data-go]').forEach(button => {
    button.addEventListener('click', () => go(Number(button.dataset.go)));
  });
  lab.querySelector('[data-reset]').addEventListener('click', () => reset(true));
  window.addEventListener('pagehide', () => reset(false));
  lab.classList.add('ready');
  reset(false);
})();
