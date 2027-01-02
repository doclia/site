# Vitrine Doclia

L’accueil est servi à `/`. Le plan `/plan` et `/sitemap.xml` couvrent les 19 pages publiques. Le générateur écrit les pages HTML et le plan XML à la racine du dépôt. Vercel les sert telles quelles. Les pages de confirmation et les erreurs restent accessibles à leurs adresses historiques, hors du plan et de l’indexation.

## Modifier les sources

- Le gabarit commun est `base.html`. Les fragments portent le suffixe `.part.html`. Modifier directement `media/doclia.css`, `media/doclia.js` ou `media/mesure.js`. Le générateur renouvelle les versions dans les URL.
- Les sources d’assistance et des pages légales sont dans ce dossier. Contrôler les CGU et la confidentialité avec les textes validés, y compris les ajouts pour Marie et le SMS.
- Les illustrations et les captures de l’application proviennent de la vitrine. Le dessin complémentaire `outils.webp` représente quatre objets scolaires. La feuille d’arithmétique fait partie des supports de démonstration de Doclia.
- Le tutoiement s’adresse aux élèves dans l’introduction de l’accueil et la page Élèves. Les AESH, familles et établissements sont vouvoyés, y compris dans les éléments communs. Ne pas ajouter d’étoiles décoratives, de scintillements ou de personnages inventés.

Depuis la racine du dépôt, régénérer et servir localement avec Python 3.

```sh
python3 outils/vitrine/generer.py
python3 -I controles/serve.py . 8787 doclia.fr
```

Ouvrir http://127.0.0.1:8787/ puis suivre les [contrôles](../../controles/LISEZMOI.md). Vérifier aussi l’impression A4 de `/fiche-famille` et de `/etablissements`.

## Campagne élève sur le site public

L’avion du haut de l’accueil mène à [Demain, dès l’aube…](https://doclia.fr/demain). Le gabarit public est `demain.html` dans ce dossier. Le film de 90 secondes, ses deux cadrages, les affiches, les pistes françaises et les transcriptions sont dans `/cinema/`. Le visiteur déclenche séparément le film et le dépliage de la feuille. L’accès à l’inscription élève est disponible dès l’arrivée. Le choix de la formule et de l’essai se fait dans l’application.

- Modifier la page dans le gabarit, puis régénérer le site. Contrôler les chemins `/demain` et `/demain#classeurs` sur téléphone et ordinateur.
- Garder hors du dépôt public les brouillons, les autres prises et les médias des épisodes en attente. Seules les ressources validées pour la mise en ligne sont livrées ici.

### Profils et Stories

La page `/go` reprend la feuille du film et propose six exemples. Elle utilise le gabarit court `go.html` dans ce dossier, le style `/cinema/go.css` et le script `/cinema/go.js`. Les médias propres aux exemples sont dans `/cinema/go/`. Le film et ses pistes françaises sont partagés avec `/demain`. La réponse modifiable reste locale et disparaît à la fermeture de l’exemple. La reformulation est préparée. Un compte est nécessaire pour utiliser ses propres textes.

Le logo renvoie à l’accueil. Le menu reste repliable à toutes les largeurs. Les rubriques sont communes avec le menu mobile de la vitrine (`rubriques.part.html` et `NAV` dans `generer.py`). Sur `/go`, le menu propose aussi l’accueil et le plan du site. La balise `details` fonctionne sans JavaScript. Le script partagé `/media/doclia.js` permet aussi de fermer le menu avec Échap ou en cliquant en dehors.

Les liens de biographie sont `https://doclia.fr/go?utm_source=instagram&utm_campaign=profil` et `https://doclia.fr/go?utm_source=tiktok&utm_campaign=profil`. Pour une Story, garder la source du réseau, remplacer `profil` par le code de l’épisode et ajouter l’ancre de l’exemple.

| Exemple | Code de campagne | Ancre |
|---|---|---|
| Voir la transformation | `le_scan` | `#scanner` |
| Voir la reformulation | `avec_mes_mots` | `#reformuler` |
| Écouter un cours | `le_son_du_papier` | `#ecouter` |
| Découvrir le minuteur | `une_chose_a_la_fois` | `#agenda` |

Si le navigateur retire l’ancre, le couple valide permet de retrouver la démonstration. Un lien explicite vers une autre démonstration conserve la priorité. La liste des codes et cette correspondance sont tenues dans `/cinema/provenance.js`. L’ancre ne va jamais au formulaire.

## Préversion de la campagne élève

Les trois pages de relecture sont accessibles par lien. Elles ont chacune une balise robots et un en-tête HTTP de non-indexation. Elles restent hors du plan du site et sans mesure d’audience. Ne jamais confondre la non-indexation avec un contrôle d’accès.

- `/preview_solo` propose un accueil qui donne la priorité aux élèves. Le rappel avec l’avion mène au cours du film. Le bandeau AESH reste juste sous l’introduction. Pour adapter l’ordre et les textes, voir `preview_solo()` dans `generer.py`, `intro-eleve.part.html` et `bandeau-aesh.part.html`.
- `/preview_solo/demain` reprend la question et la réponse du film. La fiche de Victor Hugo et le classeur de français s’agrandissent au toucher et au clavier. « Essayer Doclia » ouvre l’inscription élève, y compris dans le menu et le pied de cette page de campagne. Le film est disponible sur la page publique `/demain`.
- `/preview_solo/eleves` explique Solo par des exemples. La reformulation de la consigne est un exemple fixe qui fonctionne sans script, sans compte et sans envoi. Les boutons du contenu conduisent au formulaire élève. La formule et la durée de l’essai se choisissent dans l’application.
- Les sources des deux nouvelles pages sont `preview_solo/demain.html` et `preview_solo/eleves.html` **dans ce dossier**. Les trois pages générées se trouvent dans `preview_solo/` à la racine du dépôt, avec leur style, les trois visuels de partage de 1 200 × 630 pixels, le dessin de la poche et les deux captures de l’application. Les autres rubriques renvoient à leur version publique.

### Relecture du film sur une machine locale

La préversion `/preview_solo/demain` reste sans film. Pour tester une autre livraison avant validation, garder son dossier privé et utiliser le serveur local. Les outils de relecture sont exclus du déploiement.

Démarrer le serveur depuis la racine du site avec le dossier externe de livraison contenant les deux sous-dossiers `films/` et `visuels/`. Le premier fournit les deux montages de 90 secondes (`demain-16x9` et `demain-9x16`), chacun avec quatre extensions (`.mp4`, `.webp`, `.fr.vtt`, `.fr.txt`). Le second fournit l’image `avion-16x9.webp` et le plan silencieux `avion-16x9-leger.mp4`.

```sh
python3 -B outils/vitrine/apercu_demain.py /chemin/prive/vers/le-lot-web
```

Ouvrir http://127.0.0.1:8789/preview_solo/demain sur cette machine. Le serveur écoute uniquement en boucle locale. Il utilise un dossier temporaire qui disparaît à l’arrêt par Ctrl+C. Dans un second terminal, exécuter `DOCLIA_BASE=http://127.0.0.1:8789 python3 -I controles/demain.py` avec Chromium compatible H.264 et AAC.

- L’écran présente un seul accès au film selon l’orientation. Au déclenchement, seul le lecteur correspondant est instancié. Le cadrage reste stable pendant la lecture. Chaque version a sa propre affiche, sa piste de sous-titres et sa transcription. Sans script, le lien ouvre directement le MP4.
- L’image fixe de l’avion conserve le plan large sur téléphone. « Déplier la feuille » lance à la demande les quatre secondes silencieuses, une fois, puis affiche la ligne du classeur. Avec la réduction des animations, une économie de données signalée, une connexion 2G signalée ou sans script, le lien mène directement au classeur.
- Vérifier le retour au bouton après la fermeture du lecteur, les conditions d’essai, l’accès pour les familles, la fiche et le classeur sans son ni mouvement. Seules les ressources utiles à cette relecture sont copiées depuis le lot privé.

### Mesure de la campagne

Sur `doclia.fr`, le script `/cinema/provenance.js` relaie les deux paramètres `utm_source` et `utm_campaign` entre les pages publiques, puis vers le choix du profil ou l’inscription élève, AESH ou parent. Les chemins autorisés dans `data-pages` et le plan XML proviennent de la même liste. La connexion, les fichiers, les sites externes, les pages techniques, les archives et les préversions sont exclus.

Le transfert nécessite JavaScript et deux valeurs reconnues, présentes une seule fois. Les ancres internes sont conservées. Les liens déjà paramétrés restent intacts. Aucun identifiant, cookie ou stockage local. Un visiteur arrivé par `https://doclia.fr/go?utm_source=instagram&utm_campaign=profil` qui ouvre Tarifs puis choisit « Essayer Solo » arrive sur `https://doclia.app/register/eleve?utm_source=instagram&utm_campaign=profil`.

Chaque événement est compté au plus une fois par affichage.

- `demain_rappel` lors de l’activation du rappel de l’accueil.
- `demain_film` au premier démarrage réel du film.
- `demain_essai` au premier clic vers l’inscription élève depuis le film ou la page. Deux propriétés indiquent l’emplacement du lien et si le film avait commencé.
- `accueil_essai` et `eleves_essai` pour les clics vers le même formulaire depuis les deux autres pages.
- `go_film` au premier démarrage réel du film sur `/go`. L’écoute de l’extrait audio ne compte pas comme un film.
- `go_essai` au premier clic de `/go` vers l’inscription. Les propriétés indiquent le bouton utilisé (haut de page, bas, film ou exemple) et si le film avait commencé.

`node controles/mesure.cjs /chemin/vers/le/script-vercel.js` vérifie les événements avec le script officiel hors réseau.

Comparer les premiers clics vers l’essai aux pages vues de `/demain` sur la même période et pour la même source disponible. Un rechargement est un nouvel affichage. Une saisie directe de doclia.fr ne permet pas de reconnaître le réseau d’origine. Un clic sortant ne confirme ni la création de compte, ni le choix d’un essai, ni un achat.

## Publication et archive

- `vercel.json` redirige définitivement `/preview_new` et ses descendants vers les adresses racine. Conserver les liens déjà diffusés, les paramètres de campagne et les ancres de l’accueil. Les deux anciennes adresses de plaquettes redirigent vers les PDF publics.
- `/archive__01` contient les 18 pages de l’ancienne version et son PDF Établissements. Leurs liens de navigation restent dans l’archive. Chaque page propose un retour au site actuel. Formulaires désactivés et mesure retirée. Les ressources partagées restent aux adresses d’origine. La version d’avant bascule est aussi conservée dans Git au commit `ba1ffbe9c342275ed570e987d99b890e4410c412`.
- Chaque page de l’archive comporte une balise `noindex`. L’en-tête HTTP couvre aussi ses fichiers. Laisser les robots lire ces consignes dans les réponses. Les hôtes de prévisualisation Vercel conservent leur en-tête `noindex`. Les adresses canoniques utilisent `https://doclia.fr`.
- Les pages publiques utilisent Vercel Web Analytics sans cookie. `mesure.js` est chargé avant le script Vercel. Il filtre les URL, garde les libellés de campagne usuels et exclut les autres hôtes. Le navigateur détermine si la provenance est transmise. Les pages techniques, dont la confirmation par jeton, ne chargent aucun des deux scripts.
- Les anciens liens de confirmation et la question facultative restent fonctionnels. Les tests ne soumettent aucun formulaire. Pour les établissements, le téléphone et le courriel sont disponibles à `/etablissements#contact` et à l’impression. Cette page ne collecte aucune coordonnée.

## Plaquettes à télécharger

`/plaquettes` donne accès à cinq fiches A4. Les ancres `#eleves`, `#familles`, `#aesh`, `#ergotherapeutes` et `#etablissements` conduisent à la fiche correspondante. Chaque bouton de téléchargement pointe directement vers le fichier. L’aperçu affiche un extrait en texte redimensionnable, sans requête PDF. En l’absence de JavaScript, le lien ouvre le PDF.

- `plaquettes/catalogue.json` fixe l’ordre, les titres des cartes, les résumés et les noms proposés au téléchargement. Le poids en ko et la version des liens proviennent des fichiers présents dans `media/`.
- `plaquettes/textes.json` contient les extraits et la rédaction de quatre fiches. Le gabarit d’impression, les tarifs communs et les liens sont dans `plaquettes/fiche.html`, `plaquettes/impression.css` et `plaquettes/editer.py`. Vérifier les essais et les prix avec la page Tarifs à chaque modification.
- Pour les ergothérapeutes, le fichier fourni `Doclia_Ergotherapeutes_A4.pdf` est conservé tel quel dans `media/`. L’outil le lit uniquement pour les contrôles et la vignette. En cas de remplacement, actualiser aussi son extrait.
- Le nom sur le serveur et l’attribut `download` doivent être identiques. Certains navigateurs privilégient le nom que Vercel donne dans l’en-tête `Content-Disposition`.

La génération habituelle des pages reste en bibliothèque standard. Pour refaire les quatre PDF et les cinq vignettes, installer aussi `pdftocairo` (Poppler) et exécuter dans un environnement Python dédié, depuis la racine du dépôt.

```sh
python3 -m pip install playwright reportlab "fonttools[woff]" "pymupdf>=1.26"
python3 -m playwright install chromium
python3 outils/vitrine/plaquettes/editer.py
python3 outils/vitrine/generer.py
```

Les PDF sont balisés et utilisent la police Inter et les dessins du site. Vérifier la lisibilité de chaque A4, ses liens, son QR code et la correspondance entre l’extrait et la fiche. Les QR codes des quatre fiches générées conduisent aux adresses pérennes de l’application ou du contact Établissements.

## Démonstration et parcours

- La démo juxtapose la photo du cahier et une ligne déjà transcrite, modifiable au clavier. Le texte saisi reste dans la page et ne fait l’objet d’aucune mesure.
- L’agrandissement des captures est géré par `doclia.js`. L’ouverture crée une fenêtre avec l’image déjà renseignée. À la fermeture, elle est retirée et le lien récupère le focus. Sans JavaScript, ce lien ouvre la capture en grand.
- Dès l’accueil, « Voir la présentation » ouvre « Découvrir Doclia » (2 min 39 s). Le contenu de `presentation.part.html` reste dans un élément `template` jusqu’au clic. La fermeture interrompt le son et rend le focus au lien. Sans JavaScript, le lien va à `/demo#video`. Sous « Une photo, et après ? », le film « Le scan » (15 s) précède les trois étapes illustrées.
- Dans la présentation de l’accueil et la page Démo, « Découvrir » ouvre directement `https://doclia.app/register`. Le lien permanent reste disponible pendant toute la lecture. Dès 150,8 s et jusqu’après la dernière image, le second lien de `inscription-film.part.html` recouvre le bouton dessiné, l’adresse et le QR code du format paysage. Une reprise ou un retour à un chapitre le masque. Certains lecteurs en plein écran natif affichent uniquement le MP4. Quitter le plein écran rend les liens de la page accessibles.
- En cas de remontage, vérifier la durée de 158,56 s, le seuil dans `prepareRegistration` et les coordonnées de `.doclia-inscription` dans les deux orientations. Contrôler à la souris, au toucher et avec Tab puis Entrée. Les tests du dépôt ne quittent pas le serveur local. La génération donne une version commune aux URL du style et du script sur toutes les pages.
- La page Démo conserve l’exercice et propose quatre chapitres du film complet. Le lien sous l’exercice lance le premier passage à 59,8 secondes. Les liens de chapitre conservent la pause ou la lecture en cours. La page AESH présente « Une session avec Marie » (24,84 s) avec l’ouverture illustrée.
- Les fichiers de diffusion de Codex-Video sont servis depuis `media/`. Chaque film dispose de deux MP4, de leurs affiches, de sous-titres français WebVTT et d’une transcription. Le cadrage choisi à l’ouverture du lecteur est conservé pendant la lecture. Sans JavaScript, `picture` sélectionne l’affiche et `fond-video.svg` laisse cette image visible derrière les commandes natives.
- Dans `generer.py`, `FILMS` centralise les repères exacts et la version de chaque lot de six fichiers. Seuls les libellés sont arrondis. En cas de remplacement à noms identiques, changer la version du lot pour renouveler les URL, y compris les liens de repli. Conserver intact le film du binôme partagé avec le site public.
- Les liens communs « Essayer Doclia » du menu et du pied de page ouvrent le choix du profil dans l’application. « Essayer gratuitement » sur l’accueil ouvre le formulaire élève. Les boutons propres à un profil conservent leur destination directe. La page `/essai` reste accessible depuis le plan avec ses anciennes ancres.
- Chaque présentation des essais mentionne les 7 jours sans carte avant les 30 jours avec carte. `essais-solo.part.html` est commun à l’accueil et à la page Élèves. `essais-famille.part.html` est partagé par l’étape 2 de Familles et la fiche imprimable. La deuxième réponse de la FAQ Tarifs précise que le formulaire élève présélectionne toujours 30 jours avec carte. Il ne prend pas en charge la présélection de la formule par URL publique. Seule l’application traite les codes d’invitation.
- Marie est l’élève fictive de première déjà disponible depuis l’accueil AESH. Son essai en un clic ne demande aucun code. Seule une séance avec un élève accompagné nécessite de scanner son QR code ou de saisir les six chiffres.
- Seule la page AESH présente son portrait illustré validé. Les fichiers transparents `marie.webp` (960 px) et `marie-480.webp` (480 px) dans `media` reprennent le même dessin. Le fond menthe est appliqué en CSS.
- Le pied de page contient des liens simples vers les réseaux sociaux, dont TikTok. Aucun lecteur ou script tiers n’est embarqué.
