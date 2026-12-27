#!/usr/bin/env bash
# Включает бронь подарков в вишлисте dizainimhome.ru: ставит server/bron.py отдельной службой и открывает к ней адрес /bron/.
# Один раз из консоли сервера от root:
#   bash /opt/dizainimhome-src/deploy/add_bron.sh
# Другие сайты сервера не трогает. Повторный запуск безопасен, так же обновляется код службы.
# Убрать бронь: bash /opt/dizainimhome-src/deploy/add_bron.sh --remove (база останется в /var/lib/private/dizainimhome-bron)
set -euo pipefail
NAME=dizainimhome
DOMAIN=dizainimhome.ru
SRC=/opt/$NAME-src
SITE=/var/www/$NAME
S=$NAME-bron
CONF=/etc/nginx/sites-available/$NAME.conf
[ "$(id -u)" = 0 ] || { echo "Нужен root: зайдите в консоль сервера и запустите ещё раз."; exit 1; }

if [ "${1:-}" = "--remove" ]; then
  systemctl disable --now "$S.service" || true
  rm -f "/etc/systemd/system/$S.service" "/usr/local/lib/$NAME/bron.py"; systemctl daemon-reload
  echo "Служба брони убрана. Сайт работает, адрес /bron/ отвечает 502."; exit 0
fi

echo "== 1/4 Код службы"
install -D -m 644 -o root -g root "$SRC/server/bron.py" "/usr/local/lib/$NAME/bron.py"

echo "== 2/4 Служба $S: свой временный пользователь, без сети, без доступа к файлам сервера"
cat > "/etc/systemd/system/$S.service" <<UNIT
[Unit]
Description=Gift booking for $DOMAIN
[Service]
ExecStart=/usr/bin/python3 -I /usr/local/lib/$NAME/bron.py
DynamicUser=yes
StateDirectory=$S
RuntimeDirectory=$S
Restart=always
RestartSec=3
NoNewPrivileges=yes
PrivateNetwork=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectSystem=strict
ProtectHome=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
RestrictAddressFamilies=AF_UNIX
RestrictNamespaces=yes
LockPersonality=yes
CapabilityBoundingSet=
SystemCallFilter=@system-service
MemoryMax=128M
TasksMax=64
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable "$S.service"
systemctl restart "$S.service"
for i in 1 2 3 4 5 6 7 8 9 10; do
  curl -sf --unix-socket "/run/$S/s.sock" http://localhost/bron/zdorov >/dev/null && break
  if [ "$i" = 10 ]; then echo "Служба не ответила, сайт не тронут. Последние строки журнала:"; journalctl -u "$S" -n 20 --no-pager; exit 1; fi
  sleep 1
done

echo "== 3/4 Конфиг nginx"
OLD=$(mktemp); cp "$CONF" "$OLD"
sed "s/DOMAIN/$DOMAIN/g; s#SITEROOT#$SITE#g" "$SRC/deploy/nginx.conf" > "$CONF"
if ! nginx -t; then cp "$OLD" "$CONF"; rm -f "$OLD"; echo "Новый конфиг не прошёл проверку, вернул прежний. Сайт работает как раньше."; exit 1; fi
rm -f "$OLD"
systemctl reload nginx; sleep 1

echo "== 4/4 Проверка"
curl -s -o /dev/null -w "Главная: HTTP %{http_code} (нужно 200)\n" "https://$DOMAIN/"
curl -s -o /dev/null -w "POST на главную: HTTP %{http_code} (нужно 405)\n" -X POST -d x "https://$DOMAIN/"
curl -s -w " <- бронь (нужно {\"ok\":1})\n" "https://$DOMAIN/bron/zdorov"
echo "ГОТОВО. Напишите в чат, что бронь стоит: дальше её включат на сайте."
