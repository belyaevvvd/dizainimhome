#!/usr/bin/env bash
# Добавляет dizainimhome.ru на общий сервер (85.198.81.5), где уже работают kurerim.ru, schetomer.ru и sverimobmen.ru.
# Другие сайты не трогает. Репозиторий публичный, ключ доступа не нужен.
# Запуск из консоли сервера от root одной командой (см. README):
#   bash /opt/dizainimhome-src/deploy/add_site.sh
# Повторный запуск безопасен.
set -euo pipefail
NAME=dizainimhome
DOMAIN=dizainimhome.ru
SRC=/opt/$NAME-src
SITE=/var/www/$NAME

echo "== 1/6 Проверяю исходники"
sudo -u deploy git -C "$SRC" fetch -q origin main

echo "== 2/6 Проверяю, что домен смотрит на этот сервер"
IP=$(hostname -I | awk '{print $1}')
GOT=$(getent ahostsv4 "$DOMAIN" | awk 'NR==1{print $1}' || true)
if [ "$GOT" != "$IP" ]; then
  echo "Домен $DOMAIN пока указывает на '${GOT:-ничего}'. Запустите эту же команду через 30–60 минут."; exit 1
fi

echo "== 3/6 Папки сайта"
install -d -m 755 -o deploy -g deploy "$SITE" "$SITE/releases"
if [ ! -e "$SITE/current" ]; then
  install -d -m 755 -o deploy -g deploy "$SITE/releases/initial"
  echo '<!doctype html><meta charset="utf-8"><title>Скоро</title><p>Сайт скоро откроется.</p>' > "$SITE/releases/initial/index.html"
  echo '<!doctype html><meta charset="utf-8"><title>404</title>' > "$SITE/releases/initial/404.html"
  chown -R deploy:deploy "$SITE/releases/initial"
  sudo -u deploy ln -sfn "$SITE/releases/initial" "$SITE/current"
fi

echo "== 4/6 Сертификат Let's Encrypt"
if [ ! -e "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" ]; then
  install -d -m 755 /var/www/letsencrypt
  cat > /etc/nginx/sites-available/acme-$NAME.conf <<CONF
server { listen 80; listen [::]:80; server_name $DOMAIN www.$DOMAIN;
  location ^~ /.well-known/acme-challenge/ { root /var/www/letsencrypt; }
  location / { return 404; } }
CONF
  ln -sfn /etc/nginx/sites-available/acme-$NAME.conf /etc/nginx/sites-enabled/acme-$NAME.conf
  nginx -t && systemctl reload nginx
  WWW=""
  getent ahostsv4 "www.$DOMAIN" >/dev/null && WWW="-d www.$DOMAIN"
  certbot certonly --webroot -w /var/www/letsencrypt -d "$DOMAIN" $WWW \
    --register-unsafely-without-email --agree-tos -n --deploy-hook "systemctl reload nginx"
  rm -f /etc/nginx/sites-enabled/acme-$NAME.conf
fi

echo "== 5/6 Конфиг nginx"
sed "s/DOMAIN/$DOMAIN/g; s#SITEROOT#$SITE#g" "$SRC/deploy/nginx.conf" > /etc/nginx/sites-available/$NAME.conf
ln -sfn /etc/nginx/sites-available/$NAME.conf /etc/nginx/sites-enabled/$NAME.conf
nginx -t && systemctl reload nginx

echo "== 6/6 Автообновление из GitHub каждые 15 минут"
cat > /etc/systemd/system/$NAME-update.service <<UNIT
[Unit]
Description=Update $DOMAIN from GitHub
After=network-online.target
[Service]
Type=oneshot
User=deploy
Environment=SITE=$SITE
ExecStart=/bin/bash $SRC/deploy/update.sh
NoNewPrivileges=yes
ProtectSystem=strict
ReadWritePaths=$SRC $SITE
PrivateTmp=yes
UNIT
cat > /etc/systemd/system/$NAME-update.timer <<UNIT
[Unit]
Description=Check GitHub for $DOMAIN updates
[Timer]
OnBootSec=3min
OnUnitActiveSec=15min
Persistent=true
[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
systemctl enable --now $NAME-update.timer
sudo -u deploy SITE=$SITE bash "$SRC/deploy/update.sh" --force
curl -s -o /dev/null -w "Главная: HTTP %{http_code}\n" "https://$DOMAIN/"
echo "ГОТОВО: https://$DOMAIN"
