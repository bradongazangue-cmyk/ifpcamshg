# tuto — vidéos tutorielles de pâtisserie, en local et sans crédits

`tuto recette.json -o recette.mp4` fabrique une vidéo 1080p : carte titre, mise en place, chaque étape animée
(bol et fouet, ajout, tamisage, repos au froid, étalage/détaillage, dorure, four…), le Chef qui présente,
les étudiantes mises en avant quand elles agissent ou parlent, sous-titres, points critiques.

- Voix : Kokoro en local (Chef = `im_nicola`, étudiantes = `ff_siwis`). Champ `dit` = texte prononcé (chiffres en lettres), `texte` = sous-titre.
- Images : à côté de `recette.json`, dossier `people/` (`chef.png` détouré, `etudiante1_portrait.jpg`, `etudiante2_portrait.jpg`) et `images/`.
  Les photos ne sont pas dans ce dépôt public.
- Aperçu rapide : `tuto recette.json -o test --apercu 3,20,40` (PNG aux secondes données).
- Types de scènes : voir `illus.py` (`titre`, `ingredients`, `bol_fouet`, `ajout`, `tamiser`, `repos_froid`, `etaler`, `dorer`, `four`, `photo`, `conseils`).

Installation : `bash install.sh` (après la voix off de la branche `voixoff`).

## Tome 3 complet
- `exemples/NN-.../recette.json` : les 24 fiches (générées par `recettes/gen_tome3.py`, sauf la n°1 écrite à la main).
- `--vertical` : format 9:16 pour les réseaux sociaux (1080×1920). `batch.sh vertical|paysage` rend tout, 3 vidéos en parallèle.
- Une carte de fin (formation complète, 698 836 905, Douala Ndogbong, 50 m après Baba Hôtel) est ajoutée automatiquement ; le logo est affiché en permanence.
- Le texte prononcé est déduit du sous-titre (`parle()` : nombres et unités en toutes lettres) ; un champ `dit` le remplace si besoin.

## Version pro TikTok (`pro.py`)
`pro.py pro/NN-.../recette.json -o video.mp4` : 1080×1920, accroche, ingrédients en illustrations 3D (Fluent Emoji, MIT, à placer dans `emoji/`),
ingrédients qui tombent dans le bol avec leur quantité, astuces du Chef, sous-titres TikTok, musique générée (`musique.py`) et bruitages.
Voix : Piper français natif via les modèles sherpa-onnx sur GitHub (`tom` = Chef, `siwis` = étudiantes), dans `/opt/voix/`.
Vérification : `qa.py fichier.wav` (Whisper small local).
