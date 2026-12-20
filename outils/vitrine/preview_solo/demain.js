// Le lecteur reste dans le gabarit jusqu’à la demande du visiteur.
(() => {
  const lien = document.querySelector("[data-demain]");
  const modele = document.querySelector("#lecteur-demain");
  if (!lien || !modele || typeof HTMLDialogElement !== "function") return;

  lien.setAttribute("aria-haspopup", "dialog");
  lien.addEventListener("click", event => {
    if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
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
})();
