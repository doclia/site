// Le film et le plan silencieux ne sont demandés qu’après une action du visiteur.
(() => {
  const cadre = document.querySelector(".raccord");
  const plan = cadre.querySelector("video");
  const resultat = cadre.querySelector(".matiere");
  const ouvrir = cadre.querySelector("a");
  const annonce = cadre.querySelector("[role=status]");
  const reduire = window.matchMedia("(prefers-reduced-motion: reduce)");
  const connexion = navigator.connection;
  const economiser = connexion?.saveData || /2g/.test(connexion?.effectiveType || "");

  function montrerClasseur() {
    plan.pause();
    plan.hidden = true;
    resultat.hidden = false;
    ouvrir.querySelector("span").textContent = "Voir le classeur";
    annonce.textContent = "Victor Hugo — Demain, dès l’aube. Le cours est dans le classeur de français.";
  }

  if (!reduire.matches && !economiser) {
    ouvrir.querySelector("span").textContent = "Déplier la feuille";
    ouvrir.addEventListener("click", event => {
      event.preventDefault();
      ouvrir.querySelector("span").textContent = "Voir le classeur";
      if (reduire.matches) return montrerClasseur();
      plan.addEventListener("ended", montrerClasseur, {once: true});
      plan.addEventListener("error", montrerClasseur, {once: true});
      plan.addEventListener("playing", () => { plan.hidden = false; }, {once: true});
      plan.muted = true;
      plan.src = plan.dataset.plan;
      plan.play().catch(montrerClasseur);
    }, {once: true});
  }

  if (typeof HTMLDialogElement !== "function") return;
  document.querySelectorAll("[data-demain]").forEach(lien => {
    lien.setAttribute("aria-haspopup", "dialog");
    lien.addEventListener("click", event => {
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (!plan.paused) montrerClasseur();
      const modele = document.getElementById("lecteur-demain-" + lien.dataset.demain);
      const boite = modele.content.querySelector("dialog").cloneNode(true);
      const film = boite.querySelector("video");
      boite.querySelector("button").addEventListener("click", () => boite.close());
      boite.addEventListener("click", e => {
        if (e.target === boite) boite.close();
      });
      boite.addEventListener("close", () => {
        film.pause();
        boite.remove();
        lien.focus({preventScroll: true});
      });
      document.body.append(boite);
      boite.showModal();
      film.play().catch(() => film.focus());
    });
  });
})();
