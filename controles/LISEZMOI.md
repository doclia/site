# Vérifications de la vitrine

Lancer les commandes depuis la racine du dépôt. Les répertoires `controles`, `outils` et `captures` sont exclus du déploiement. Les scénarios Playwright utilisent Chromium. Installer Playwright avec `python3 -m pip install playwright`, puis `python3 -m playwright install chromium`. Installer axe-core hors du dépôt avec `npm install axe-core`.

## Préparer le serveur local

```sh
python3 outils/vitrine/generer.py --check
python3 outils/verifier.py
python3 controles/marqueurs.py
python3 -I controles/serve.py . 8787 doclia.fr
```

Le nom `doclia.fr` simule les en-têtes de production sur le serveur local. Sans cet argument, le serveur simule un hôte de prévisualisation non indexable. Le script Vercel local est vide. En cas de changement de port, adapter `DOCLIA_BASE` dans le second terminal.

## Tester la version générée

```sh
export DOCLIA_BASE=http://127.0.0.1:8787
python3 -I controles/vitrine.py
python3 -I controles/publication.py
python3 -I controles/check.py /tmp/doclia-pages
python3 -I controles/menu.py /tmp/doclia-menu
python3 -I controles/clavier.py
python3 -I controles/spacing.py
python3 -I controles/axe_run.py /chemin/vers/axe.min.js
python3 -I controles/empreinte_legales.py /chemin/vers/Doclia_Pages_Legales_Application.md "$DOCLIA_BASE"
```

- `vitrine.py` vérifie les pages et le plan XML, les ressources, les textes clés, les ancres, les formulaires sans envoi, les téléchargements, les films, le clavier et les parcours tactiles. Utiliser uniquement le serveur local. Pour les vérifications de lecture, choisir aussi un navigateur qui lit H.264 et AAC.
- `publication.py` examine les redirections permanentes, les paramètres, les archives en lecture seule et la vraie réponse 404. On peut le relancer après publication avec `DOCLIA_BASE=https://doclia.fr`.
- `check.py` capture les pages à 390, 820 et 1 440 px. Relire le rendu de l’accueil, des films, du menu et des pages modifiées. `menu.py` inclut les seuils de changement de navigation et le cas sans JavaScript.
- `clavier.py` relève les éléments atteints et les indicateurs de focus. `spacing.py` augmente l’espacement du texte. `axe_run.py` exécute les règles automatiques à 390 et 1 440 px. Compléter par un essai manuel au clavier.
- `empreinte_legales.py` compare le texte visible des CGU et de la politique aux textes de référence, date exclue. Avec la version 0.15, il insère les six mentions validées sur Marie et le SMS.

## Campagne élève

- Lancer `python3 -B -I controles/go.py` pour vérifier les clics des deux profils et des quatre Stories, au clavier et en simulation tactile. Le navigateur reçoit les fichiers du serveur local sous l’origine attendue par le script. Les clics d’inscription sont interceptés, tout comme les mesures Vercel. Avec `DOCLIA_BASE=https://doclia.fr`, le test utilise la page publique. L’option `DOCLIA_LIRE_FORMULAIRE=1` vérifie séparément les données remises au formulaire élève par six requêtes GET sans exécuter les scripts de l’application. Aucun compte n’est créé.
- Le même contrôle ouvre le menu de `/go`, vérifie sa fermeture au clavier et par clic extérieur, puis suit les liens via Tarifs, Démo, l’accueil, Élèves, Familles et AESH. Il vérifie aussi qu’une source sans campagne reste un accès direct. `vitrine.py` teste le menu sans JavaScript et compare les chemins autorisés aux pages publiques.
- Vérifier sur `/go` les six exemples, les captures et le raccourci de l’essai sur le premier écran. La feuille et la reformulation utilisent des exemples préparés. Le lecteur audio et le film attendent une action. Relire le rendu réduit en mouvement et les réglages de texte à 150 % et 200 %, y compris le menu ouvert en portrait et en paysage.
- Lancer `python3 -B -I controles/campagne.py` avec le serveur local sur le port 8787. Relancer avec `DOCLIA_BASE=https://doclia.fr` après déploiement. Le contrôle intercepte les envois Vercel et la navigation vers l’inscription pour éviter de créer des données. Pour choisir un autre Chromium compatible H.264, préciser `CHROMIUM=/chemin/vers/chromium`. Le dossier facultatif `DOCLIA_CAPTURES` doit être situé hors du dépôt.

- Tester les trois adresses `/preview_solo`, `/preview_solo/demain` et `/preview_solo/eleves`. Vérifier le rappel, les captures du cours et du classeur, la reformulation et la destination des boutons, y compris avec JavaScript désactivé.
- Vérifier le statut 200, les deux consignes de non-indexation et l’absence de requête de mesure. Le film de campagne reste absent de ces trois préversions. Pour y tester une autre livraison, suivre la [procédure locale](../outils/vitrine/README.md#relecture-du-film-sur-une-machine-locale).
- L’essai des événements de campagne dans `mesure.cjs` utilise uniquement des requêtes simulées. Garder la simulation hors des pages de préversion.

## Mesure et déploiement

Récupérer depuis `https://doclia.fr/_vercel/insights/script.js` le script officiel du site dans un fichier de test. Lancer `node controles/mesure.cjs /chemin/vers/script.js` pour contrôler les données de visite et de provenance hors réseau. Ce test n’envoie rien et ne lit pas le tableau de bord Vercel.

Le client Vercel écarte les visites de navigateurs automatisés. Dans ce cas, `campagne.py` contrôle dans `window.vaq` que le lecteur demande exactement une fois la mesure de la lecture effective. Les résultats du contrôle ne permettent pas de conclure à la réception de données réelles dans Vercel.

Après déploiement, vérifier les URL canoniques, les pages et les fichiers réellement servis, le code HTTP et les en-têtes de l’archive. Vérifier la lecture des films dans les deux orientations, avec et sans script. Contrôler le lien permanent et la zone du bouton du film avant, pendant et après la dernière image. Vérifier la provenance des visites réelles dans Web Analytics lorsque le tableau de bord est accessible.
