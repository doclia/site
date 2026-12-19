# Aperçu de la vitrine Doclia

L’accueil est servi à `/preview_new`. Le plan `/preview_new/plan` donne accès à toutes les pages, écrans d’erreur et de confirmation compris.

## Modifier l’aperçu

- Modifier les contenus et les composants dans ce dossier. Le gabarit commun est `base.html` et les fragments partagés portent le suffixe `.part.html`.
- Les fichiers `preview_new/media/doclia.css` et `preview_new/media/doclia.js` sont modifiés directement. Les pages HTML du dossier `preview_new` sont générées et versionnées. Vercel les sert telles quelles.
- Les illustrations et les captures de l’application proviennent de la vitrine. Le dessin complémentaire `outils.webp` représente quatre objets scolaires. La feuille d’arithmétique fait partie des supports de démonstration de Doclia.
- Le tutoiement s’adresse aux élèves dans l’introduction de l’accueil et la page Élèves. Les AESH, familles et établissements sont vouvoyés, y compris dans les éléments communs. Ne pas ajouter d’étoiles décoratives, de scintillements ou de personnages inventés.
- Le texte de l’assistance et des pages légales vient des pages à la racine. Seule la phrase concernant l’ouverture des comptes dans les conditions d’utilisation est alignée sur la rédaction validée après le 4 décembre. Le générateur n’écrit jamais dans les pages de la vitrine existante.

Depuis la racine du dépôt, régénérer et servir localement avec Python 3.

```sh
python3 outils/preview_new/generer.py
python3 -I controles/serve.py . 8787 doclia.fr
```

Ouvrir http://127.0.0.1:8787/preview_new puis exécuter dans un autre terminal les contrôles ci-dessous. Le dernier utilise Playwright et Chromium comme les [autres contrôles](../../controles/LISEZMOI.md).

```sh
python3 outils/preview_new/generer.py --check
python3 outils/verifier.py
python3 controles/marqueurs.py
python3 -I controles/preview_new.py
```

Pour une relecture visuelle, contrôler aussi le format d’impression A4 de `/fiche-famille` et `/etablissements` sous le préfixe de l’aperçu.

## Périmètre

- La balise robots de chaque page et les en-têtes HTTP des deux règles de `vercel.json` indiquent `noindex, nofollow, noarchive`. Le site actuel et le fichier sitemap ne renvoient pas à l’aperçu. Toute personne disposant de l’adresse peut le consulter.
- La démo juxtapose la photo du cahier et une ligne déjà transcrite, modifiable au clavier. Le texte saisi reste dans la page. Aucun appel de reconnaissance de texte, stockage local, outil de mesure ou envoi de formulaire métier.
- La démo et la page AESH partagent le film actuel du binôme et ses quatre chapitres. Le lien du scanner dans la démo reprend le premier chapitre à 21 secondes. Lors du changement de film, recaler les liens et leurs attributs `data-cue` dans `film.part.html` et `demo.html`. Le lecteur attend une action pour démarrer.
- Les champs des deux formulaires de simulation sont dépourvus de nom. Seule la page de confirmation locale s’ouvre. L’impression utilise la fonction native du navigateur.
- Les inscriptions ouvrent directement le formulaire élève (y compris pour la famille) ou AESH de l’application. La page `/preview_new/essai` reste accessible depuis le plan et conserve ses anciennes ancres. Quand le profil est inconnu, le lien commun ouvre le choix du compte dans l’application.
- Le formulaire élève présélectionne 30 jours avec carte et propose aussi 7 jours sans carte. Il ne prend pas en charge la présélection de la formule par URL publique. Seule l’application traite les codes d’invitation.
- Marie est l’élève fictive de première déjà disponible depuis l’accueil AESH. Son essai en un clic ne demande aucun code. Seule une séance avec un élève accompagné nécessite de scanner son QR code ou de saisir les six chiffres.
- Seule la page AESH présente son portrait illustré validé. Les fichiers transparents `marie.webp` (960 px) et `marie-480.webp` (480 px) dans `preview_new/media` reprennent le même dessin. Le fond menthe est appliqué en CSS.
- Le pied de page contient des liens simples vers les réseaux sociaux, dont TikTok. Aucun lecteur ou script tiers n’est embarqué.
