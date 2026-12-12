#!/bin/bash
# rend toutes les fiches pro2 en parallèle (3 à la fois), saute celles déjà faites
cd /opt/tuto; OUT=/mnt/project-files/tome3/tiktok
ls -d pro2/*/ | xargs -P 3 -I{} bash -c 'd={}; n=$(basename $d); o='$OUT'/$n-tiktok.mp4; [ -s "$o" ] && exit 0; .venv/bin/python pro2.py $d/recette.json -o /tmp/r_$n.mp4 > /tmp/log_$n.txt 2>&1 && mv /tmp/r_$n.mp4 "$o" && echo "OK $n" || echo "ECHEC $n"'
