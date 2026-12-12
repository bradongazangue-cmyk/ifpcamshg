#!/bin/bash
# batch.sh FORMAT(vertical|paysage) : rend toutes les recettes, 3 en parallèle, saute celles déjà faites
F=$1; OUT=/mnt/project-files/tome3/$F; FLAG=""; [ "$F" = vertical ] && FLAG=--vertical
ls -d /opt/tuto/recettes/[0-9]*/ | xargs -P 3 -I{} bash -c '
d={}; n=$(basename $d); o='"$OUT"'/$n.mp4
[ -s "$o" ] && exit 0
cd $d && /opt/tuto/.venv/bin/python /opt/tuto/tuto.py recette.json '"$FLAG"' -o /tmp/render_'"$F"'_$n.mp4 > /tmp/logs/'"$F"'_$n.log 2>&1 && mv /tmp/render_'"$F"'_$n.mp4 "$o" && rm -f /tmp/render_'"$F"'_$n.mp4.minutage.json && echo "OK $n" || echo "ERREUR $n"
'
