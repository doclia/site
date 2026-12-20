// À charger uniquement après validation de la campagne, avec la mesure habituelle.
// Un premier geste par catégorie et par affichage. Aucune mémoire entre les pages.
(() => {
  if (location.hostname !== "doclia.fr" || !["/", "/demain"].includes(location.pathname)) return;
  const vus = new Set();
  function noter(name, data = {}) {
    if (vus.has(name) || typeof window.va !== "function") return;
    vus.add(name);
    window.va("event", {name, data});
  }

  function suivre(event) {
    if (event.defaultPrevented || (event.type === "auxclick" && event.button !== 1)) return;
    const lien = event.target.closest("a[href]");
    if (!lien) return;
    if (location.pathname === "/") {
      if (lien.matches(".rappel") && lien.pathname === "/demain") noter("demain_rappel");
    } else if (lien.href === "https://doclia.app/register/eleve") {
      const emplacement = lien.closest("header") ? "menu" : lien.closest("footer") ? "pied" :
        lien.closest("dialog") ? "film" : lien.closest(".demain") ? "haut" : "bas";
      noter("demain_essai", {emplacement, film: vus.has("demain_film")});
    }
  }

  document.addEventListener("click", suivre);
  document.addEventListener("auxclick", suivre);
  document.addEventListener("playing", event => {
    if (location.pathname === "/demain" && event.target.matches(".film-demain video")) {
      noter("demain_film");
    }
  }, true);
})();
