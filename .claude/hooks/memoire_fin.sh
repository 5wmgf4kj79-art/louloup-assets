#!/bin/bash
# Mémoire partagée (règle d'Ivan, 12 déc.) : à la fin de chaque réponse, le travail commité de la conversation
# rejoint le cerveau commun (branche main), pour que toutes les conversations le connaissent.
IN=$(cat); echo "$IN" | grep -q '"stop_hook_active" *: *true' && exit 0
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
git rev-parse --git-dir >/dev/null 2>&1 || exit 0
B=$(git rev-parse --abbrev-ref HEAD); [ "$B" = "HEAD" ] && exit 0
git fetch -q origin main 2>/dev/null || exit 0
[ "$(git rev-list --count origin/main..HEAD)" = "0" ] && exit 0
if [ "$B" != "main" ] && [ "$(git rev-list --count HEAD..origin/main)" != "0" ]; then
  if ! git merge -q --no-edit origin/main >/dev/null 2>&1; then
    git merge --abort >/dev/null 2>&1
    echo "Mémoire partagée : ta branche $B et main ont des changements qui se contredisent. Fais git merge origin/main, règle les conflits (garde tout ce qu'Ivan a validé), commit, puis git push origin HEAD:main." >&2; exit 2
  fi
fi
for i in 1 2 3; do git push -q origin HEAD:main 2>/dev/null && { git push -q origin HEAD 2>/dev/null; exit 0; }; sleep 3; done
echo "Mémoire partagée : impossible de pousser sur main. Fais : git fetch origin main && git merge origin/main && git push origin HEAD:main" >&2; exit 2
