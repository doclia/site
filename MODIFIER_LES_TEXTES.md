# Modifier les textes de doclia.fr

1. Repérer la page dans [outils/vitrine](outils/vitrine). Pour l’accueil, ouvrir `index.html`, `intro-eleve.part.html` et `bandeau-aesh.part.html`. Les accroches des deux versions sont dans `generer.py` sous `accrocheEleve`. Les deux propositions de pages « Demain » et « Élèves » sont dans [outils/vitrine/preview_solo](outils/vitrine/preview_solo). Pour les liens du menu et du pied de page, ouvrir `base.html` et vérifier les libellés de `NAV` dans `generer.py`. Les fichiers `*.part.html` sont des blocs communs.
2. Modifier le texte dans la source en conservant les balises, les champs entre doubles accolades et les identifiants des liens. Les fichiers HTML à la racine et le plan XML sont générés. La prochaine génération écrasera toute modification faite directement dans ces fichiers.
3. Garder l’apostrophe typographique et l’espace fine insécable avant la ponctuation double. Tutoyer les élèves dans leur espace et vouvoyer les adultes. Citer les 7 jours sans carte avant les 30 jours avec carte.
4. Exécuter `python3 outils/vitrine/generer.py` depuis la racine. Inclure les pages générées et les sources dans la même demande de fusion. Suivre les [contrôles](controles/LISEZMOI.md), puis relire l’aperçu Vercel sur ordinateur et téléphone.
5. Le CEO valide la publication. La fusion dans `main` déclenche le déploiement. Garder `archive__01/` comme témoin de l’ancienne version.

Les consignes propres aux plaquettes, aux lecteurs, aux liens historiques et à la mesure d’audience figurent dans [le guide de la vitrine](outils/vitrine/README.md).
