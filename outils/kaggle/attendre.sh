#!/bin/bash
# Attend la fin d'une demande Kaggle : bash outils/kaggle/attendre.sh montagne_anim [minutes]
# Relance le robot de suivi toutes les 15 min et s'arrête dès que la release res-<demande>-… existe.
R=5wmgf4kj79-art/louloup-assets; N=$1; FIN=$((SECONDS + ${2:-115} * 60))
while [ $SECONDS -lt $FIN ]; do
  T=$(gh api "repos/$R/releases?per_page=5" --jq '.[]|[.tag_name,.name]|@tsv' 2>/dev/null | grep "res-$N-" | head -1)
  [ -n "$T" ] && { echo "FINI : $T"; exit 0; }
  gh api -X POST "repos/$R/actions/workflows/kaggle-suivi.yml/dispatches" -f ref=main >/dev/null 2>&1 || echo "suivi non relancé $(date -u +%H:%M)"
  sleep 900
done
echo "PAS FINI après ${2:-115} min"; exit 2
