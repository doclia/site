/* Interactions de la vitrine. Ni appel réseau, ni stockage. */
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

  // La capture n’existe dans la fenêtre que pendant son agrandissement.
  // Sans dialogue natif, le lien ouvre directement le fichier.
  if (typeof HTMLDialogElement === 'function') {
    // L’extrait reste lisible sur téléphone, sans charger le PDF à l’avance.
    document.querySelectorAll('.brochure .paper').forEach(link => {
      link.setAttribute('aria-haspopup', 'dialog');
      link.addEventListener('click', event => {
        if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        const template = link.closest('.brochure').querySelector('template');
        const dialog = template.content.querySelector('dialog').cloneNode(true);
        event.preventDefault();
        dialog.querySelector('button').addEventListener('click', () => dialog.close());
        dialog.addEventListener('click', e => {
          if (e.target === dialog) dialog.close();
        });
        dialog.addEventListener('close', () => {
          dialog.remove();
          link.focus({preventScroll: true});
        });
        document.body.append(dialog);
        dialog.showModal();
      });
    });

    document.querySelectorAll('a.zoom').forEach(link => {
      link.addEventListener('click', event => {
        if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        const dialog = document.createElement('dialog');
        dialog.className = 'zoom-dialog';
        if (link.dataset.zoom) dialog.classList.add('zoom-dialog--' + link.dataset.zoom);
        const close = document.createElement('button');
        close.type = 'button';
        close.className = 'zoom-dialog__fermer';
        close.textContent = 'Fermer';
        const frame = document.createElement('div');
        frame.className = 'zoom-dialog__cadre';
        frame.tabIndex = 0;
        const image = new Image();
        image.alt = link.querySelector('img')?.alt || link.dataset.texte || 'Capture agrandie';
        image.src = link.getAttribute('href');
        dialog.setAttribute('aria-label', image.alt);
        frame.append(image);
        dialog.append(close, frame);
        dialog.addEventListener('click', e => {
          if (e.target !== image) dialog.close();
        });
        dialog.addEventListener('close', () => {
          dialog.remove();
          link.focus({preventScroll: true});
        });
        document.body.append(dialog);
        dialog.showModal();
        close.focus();
      });
    });
  }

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

  // Conserver le cadrage d’ouverture et la position si le téléphone pivote.
  function prepareFilm(film) {
    const source = Array.from(film.querySelectorAll('source')).find(item =>
      !item.media || window.matchMedia(item.media).matches);
    film.parentElement.classList.add(source.media ? 'portrait' : 'paysage');
    film.poster = source.dataset.poster;
    film.src = source.getAttribute('src');
    const link = film.parentElement.querySelector('.doclia-inscription');
    if (link) prepareRegistration(film, link);
  }

  const template = document.querySelector('template.lecteur-source');
  if (template) template.replaceWith(template.content);
  const film = document.getElementById('lecteur');
  const presentation = document.querySelector('[data-presentation]');
  if (presentation && typeof HTMLDialogElement === 'function') {
    // Aucun téléchargement de la présentation avant le clic dans l’accueil.
    presentation.setAttribute('aria-haspopup', 'dialog');
    presentation.addEventListener('click', event => {
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      film.pause();
      const dialog = document.getElementById('film-accueil').content.querySelector('dialog').cloneNode(true);
      const player = dialog.querySelector('video');
      prepareFilm(player);
      dialog.querySelector('button').addEventListener('click', () => dialog.close());
      dialog.addEventListener('click', e => {
        if (e.target === dialog) dialog.close();
      });
      dialog.addEventListener('close', () => {
        player.pause();
        dialog.remove();
        presentation.focus({preventScroll: true});
      });
      document.body.append(dialog);
      dialog.showModal();
      player.play().catch(() => player.focus());
    });
  }

  if (film) {
    prepareFilm(film);
    const launch = document.querySelector('.scan-play');
    if (launch) {
      launch.hidden = false;
      film.controls = false;
      launch.addEventListener('click', () => {
        launch.hidden = true;
        film.controls = true;
        film.focus({preventScroll: true});
        film.play().catch(() => film.focus());
      });
      film.addEventListener('ended', () => {
        launch.querySelector('span').textContent = 'Revoir le scan';
        launch.hidden = false;
      });
      film.addEventListener('play', () => { launch.hidden = true; });
    }

    // Les liens extérieurs lancent la lecture. Un chapitre de la démo
    // respecte la pause, y compris au premier clic avant le chargement.
    let pendingCue;
    film.addEventListener('loadedmetadata', () => {
      if (pendingCue !== undefined) {
        film.currentTime = pendingCue;
        pendingCue = undefined;
      }
    });
    document.querySelectorAll('[data-cue]').forEach(link => {
      const chapter = link.closest('.chapters');
      if (chapter) link.href = film.getAttribute('src') + '#t=' + link.dataset.cue;
      link.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        film.focus({preventScroll: true});
        film.scrollIntoView({block: 'center'});
        const cue = Number(link.dataset.cue);
        const keepPaused = chapter && document.body.classList.contains('p-demo') && film.paused;
        if (film.readyState >= HTMLMediaElement.HAVE_METADATA) {
          film.currentTime = cue;
        } else {
          pendingCue = cue;
          if (keepPaused) film.preload = 'auto';
        }
        if (!keepPaused) film.play().catch(() => film.focus());
      });
    });
  }

  // Le carton final est intégré à l’image. Ce lien appartient à la page
  // et fonctionne aussi dans le lecteur ouvert depuis l’accueil.
  function prepareRegistration(video, link) {
    if (!video.dataset.film.endsWith('/decouvrir')) return;
    let frame;
    function sync() {
      cancelAnimationFrame(frame);
      const ready = video.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA &&
        !video.error && !video.seeking && Math.abs(video.duration - 158.56) < 0.1;
      const active = ready && video.currentTime >= 150.8;
      if (!active && document.activeElement === link) video.focus({preventScroll: true});
      if (link.hidden === active) link.hidden = !active;
      // timeupdate peut espacer deux notifications de plusieurs images.
      if (ready && !active && !video.paused && video.currentTime >= 149.8) {
        frame = requestAnimationFrame(sync);
      }
    }
    for (const name of ['loadedmetadata', 'loadeddata', 'resize', 'timeupdate', 'play',
                        'playing', 'pause', 'seeking', 'seeked', 'ended', 'emptied', 'error']) {
      video.addEventListener(name, sync);
    }
    link.addEventListener('click', () => video.pause());
    sync();
  }
})();
