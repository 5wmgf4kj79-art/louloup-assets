#!/bin/bash
# Mémoire partagée (règle d'Ivan, 12 déc.) : chaque conversation démarre avec le cerveau commun (branche main) le plus récent,
# et voit les conversations dont les changements ne sont pas encore dans main.
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
git rev-parse --git-dir >/dev/null 2>&1 || exit 0
git fetch -q origin main 2>/dev/null || exit 0
B=$(git rev-parse --abbrev-ref HEAD)
if [ "$B" = "main" ]; then
  git merge -q --ff-only origin/main >/dev/null 2>&1
elif [ "$(git rev-list --count HEAD..origin/main)" != "0" ]; then
  if git merge -q --no-edit origin/main >/dev/null 2>&1; then echo "Mémoire partagée : le cerveau commun (main) a été fusionné dans la branche $B."
  else git merge --abort >/dev/null 2>&1; echo "⚠️ Mémoire partagée : la fusion de main dans $B a des conflits. Avant de travailler : git merge origin/main, régler les conflits (garder tout ce qu'Ivan a validé), commit."; fi
fi
git fetch -q origin '+refs/heads/claude/*:refs/remotes/origin/claude/*' 2>/dev/null
L=""
for b in $(git branch -r --no-merged origin/main 2>/dev/null | grep 'origin/claude/'); do
  [ "$b" = "origin/$B" ] && continue
  L="$L
  - $b : $(git rev-list --count origin/main..$b) changement(s), dernier le $(git log -1 --format='%ad : %s' --date=short $b)"
done
[ -n "$L" ] && echo "⚠️ Mémoire partagée : ces conversations ont des changements qui ne sont pas encore dans le cerveau commun (main). S'ils concernent ta tâche, fusionne-les dans main (règle de CLAUDE.md) :$L"
exit 0
