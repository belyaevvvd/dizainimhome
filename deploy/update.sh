#!/usr/bin/env bash
# Выкладка новой версии сайта. Работает на сервере от пользователя deploy (без root).
# Таймер запускает его каждые 15 минут: если в GitHub появился новый коммит (в том числе
# еженедельное обновление реестра), сайт собирается и атомарно переключается. Хранятся 5 последних версий.
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
SITE="${SITE:?не задан SITE}"
cd "$SRC"
git fetch -q origin main
NEW=$(git rev-parse origin/main)
CUR=$(cat "$SITE/rev.txt" 2>/dev/null || true)
# Отложенные подборки: если наступило время из next_publish.txt, пересобираем без нового коммита
DUE=""
NEXT=$(head -1 "$SITE/current/next_publish.txt" 2>/dev/null || true)
if [ -n "$NEXT" ] && [ "$(TZ=Asia/Yekaterinburg date +%Y-%m-%dT%H:%M)" \> "$NEXT" -o "$(TZ=Asia/Yekaterinburg date +%Y-%m-%dT%H:%M)" = "$NEXT" ]; then DUE=1; fi
if [ "$NEW" = "$CUR" ] && [ "${1:-}" != "--force" ] && [ -z "$DUE" ]; then exit 0; fi
git reset -q --hard "$NEW"
git clean -qfdx
NOW=$(TZ=Asia/Yekaterinburg date +%Y-%m-%dT%H:%M:%S%:z)
python3 build.py --out dist
REL="$SITE/releases/$(date +%Y%m%d-%H%M%S)"
cp -r dist "$REL"
printf '%s\n%s\n' "$NEW" "$NOW" > "$REL/rev.txt"
PREV=$(readlink -f "$SITE/current" || true)
ln -sfn "$REL" "$SITE/current.new" && mv -T "$SITE/current.new" "$SITE/current"
echo "$NEW" > "$SITE/rev.txt"
python3 "$SRC/deploy/indexnow.py" "$REL" "$PREV" || true
ls -1dt "$SITE"/releases/*/ | tail -n +6 | xargs -r rm -rf
echo "Выложена версия $NEW"
