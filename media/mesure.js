// Ne conserver que les libellés de campagne, jamais le fragment ni les autres paramètres.
// Vercel lit cette file au chargement du script différé suivant. Aucun identifiant créé ici.
window.vaq = window.vaq || [];
window.vaq.push(["beforeSend", function (event) {
  if (location.hostname !== "doclia.fr") return null;
  const url = new URL(event.url);
  const campagne = new URLSearchParams();
  for (const nom of ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"]) {
    const valeur = url.searchParams.get(nom);
    if (valeur && /^[a-z0-9._-]{1,64}$/i.test(valeur)) campagne.set(nom, valeur);
  }
  url.search = campagne.toString();
  url.hash = "";
  return { ...event, url: url.href };
}]);
