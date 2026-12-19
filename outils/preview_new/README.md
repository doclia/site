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
- L’agrandissement des captures est géré par `doclia.js`. L’ouverture crée une fenêtre avec l’image déjà renseignée. À la fermeture, elle est retirée et le lien récupère le focus. Sans JavaScript, ce lien ouvre la capture en grand.
- Dès l’accueil, « Voir la présentation » ouvre « Découvrir Doclia » (2 min 39 s). Le contenu de `presentation.part.html` reste dans un élément `template` jusqu’au clic. La fermeture interrompt le son et rend le focus au lien. Sans JavaScript, le lien va à `/preview_new/demo#video`. Sous « Une photo, et après ? », le film « Le scan » (15 s) précède les trois étapes illustrées.
- Dans la présentation de l’accueil et la page Démo, « Découvrir » ouvre directement `https://doclia.app/register`. Le lien permanent reste disponible pendant toute la lecture. Dès 150,8 s et jusqu’après la dernière image, le second lien de `inscription-film.part.html` recouvre le bouton dessiné, l’adresse et le QR code du format paysage. Une reprise ou un retour à un chapitre le masque. Certains lecteurs en plein écran natif affichent uniquement le MP4. Quitter le plein écran rend les liens de la page accessibles.
- En cas de remontage, vérifier la durée de 158,56 s, le seuil dans `prepareRegistration` et les coordonnées de `.doclia-inscription` dans les deux orientations. Contrôler à la souris, au toucher et avec Tab puis Entrée. Les tests du dépôt ne quittent pas le serveur local. La génération donne une version commune aux URL du style et du script sur les trois pages avec lecteur.
- La page Démo conserve l’exercice et propose quatre chapitres du film complet. Le lien sous l’exercice lance le premier passage à 59,8 secondes. Les liens de chapitre conservent la pause ou la lecture en cours. La page AESH présente « Une session avec Marie » (24,84 s) avec l’ouverture illustrée.
- Les fichiers de diffusion de Codex-Video sont servis depuis `preview_new/media/`. Chaque film dispose de deux MP4, de leurs affiches, de sous-titres français WebVTT et d’une transcription. Le cadrage choisi à l’ouverture du lecteur est conservé pendant la lecture. Sans JavaScript, `picture` sélectionne l’affiche et `fond-video.svg` laisse cette image visible derrière les commandes natives.
- Dans `generer.py`, `FILMS` centralise les repères exacts et la version de chaque lot de six fichiers. Seuls les libellés sont arrondis. En cas de remplacement à noms identiques, changer la version du lot pour renouveler les URL, y compris les liens de repli. Conserver intact le film du binôme partagé avec le site public.
- Depuis la page Établissements, « Parler de mon projet » mène à `#contact`. Le téléphone et le courriel sont repris de la page publique et restent visibles à l’impression. Cette page ne collecte aucune coordonnée. L’ancien formulaire de rappel et ses deux écrans de simulation ont été retirés de la préversion.
- Seul le questionnaire facultatif de l’ancienne liste d’attente reste simulé. Ses champs sont dépourvus de nom et la confirmation est locale.
- Les liens communs « Essayer Doclia » du menu et du pied de page ouvrent le choix du profil dans l’application. « Essayer gratuitement » sur l’accueil ouvre le formulaire élève. Les boutons propres à un profil conservent leur destination directe. La page `/preview_new/essai` reste accessible depuis le plan avec ses anciennes ancres.
- Chaque présentation des essais mentionne les 7 jours sans carte avant les 30 jours avec carte. `essais-solo.part.html` est commun à l’accueil et à la page Élèves. `essais-famille.part.html` est partagé par l’étape 2 de Familles et la fiche imprimable. La deuxième réponse de la FAQ Tarifs précise que le formulaire élève présélectionne toujours 30 jours avec carte. Il ne prend pas en charge la présélection de la formule par URL publique. Seule l’application traite les codes d’invitation.
- Marie est l’élève fictive de première déjà disponible depuis l’accueil AESH. Son essai en un clic ne demande aucun code. Seule une séance avec un élève accompagné nécessite de scanner son QR code ou de saisir les six chiffres.
- Seule la page AESH présente son portrait illustré validé. Les fichiers transparents `marie.webp` (960 px) et `marie-480.webp` (480 px) dans `preview_new/media` reprennent le même dessin. Le fond menthe est appliqué en CSS.
- Le pied de page contient des liens simples vers les réseaux sociaux, dont TikTok. Aucun lecteur ou script tiers n’est embarqué.
