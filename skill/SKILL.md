---
name: voix-off
description: >-
  Voix off illimitée et gratuite en local (Kokoro + Piper, sans crédits), en dialogue homme/femme.
  À utiliser par défaut dès que l'utilisateur veut une voix off, une narration, ou montre une vidéo
  à sonoriser. Creative Claw (payant) seulement sur demande explicite ou pour une voix clonée.
---
# Voix off locale illimitée

Outils : `voixoff` (une voix), `voixoff-duo` (dialogue homme/femme calé sur la vidéo), `voixoff-qa` (vérification).
Voix : F = femme (Kokoro ff_siwis), H = homme (Piper « tom », français natif).
Si une commande manque : `bash /opt/voixoff-src/install.sh` (ou recloner github.com/bradongazangue-cmyk/voixoff).

## Dès qu'une vidéo est montrée (préférence de l'utilisateur : dialogue homme/femme, modulé, séduisant)
1. Durée : `ffprobe -v error -show_entries format=duration -of csv=p=0 VIDEO`.
2. Relever les sous-titres avec leur minutage : bandeau du bas, 1 image/s avec l'horodatage, en planche
   (`fps=1,crop=1080:260:0:1520,scale=360:-1,drawtext=text='%{pts\:hms}':...,tile=3xN`), puis Read.
   Lire en pleine résolution les textes longs affichés à l'écran (ex. copie modèle) et les caler sur leur apparition.
3. Écrire `duo.tsv` : `temps<TAB>voix<TAB>texte`. Voix `H`, `F`, `H!` (énergique), `F:0.97` (débit).
   Répartition qui plaît : H annonce, explique et répond ; F pose les questions ; on alterne dans l'appel à l'action ;
   la copie modèle est lue par une seule voix, du genre qui colle au texte (« réservée » → F).
   Modulation : « … » pour une pause de suspense, « ! » pour l'énergie, virgules pour respirer.
4. `voixoff-duo duo.tsv VIDEO SORTIE_VOIXOFF.mp4` (`--music 0.8` = volume du son d'origine, baissé sous la voix).
   L'outil accélère tout seul une réplique qui déborde ; si c'est plus de x1.15, raccourcir le texte ou décaler.
5. `voixoff-qa SORTIE_VOIXOFF_voix.wav` et corriger ce qui sonne faux, puis refaire l'étape 4.
6. Envoyer avec SendUserFile.

## Prononciation (testé)
- Chiffres et sigles en toutes lettres : « niveau C un », « pack quatre C deux », « neuf mille huit cents francs CFA »,
  numéros en groupes (« six cent soixante-quinze, neuf cent trente-six, trois cent vingt-quatre »).
- « WhatsApp » → écrire « Ouatsape ». « document 2 » → « document deux ».
- « je » seul s'entend « jeu » → « Pas de « je pense » dans la partie 1 ».
- Éviter les liaisons gênantes (« pas toujours « et » » → « pas seulement « et » »).
- Douala/Ndogbong : voix F, « À Douala, quartier Ndogbong, juste après Baba Hôtel. »

## Voix seule
`voixoff "texte" -o sortie.mp3` · `voixoff -f script.txt --video V.mp4 -o V_vo.mp4 --keep-audio` · `--speed 0.9..1.2`
