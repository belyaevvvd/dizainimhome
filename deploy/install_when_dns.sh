#!/usr/bin/env bash
# Ставит на сервере повтор установки dizainimhome.ru каждые 35 минут, пока домен не заработает.
# Как только deploy/add_site.sh пройдёт до конца, повтор сам выключается и удаляется.
# Запуск из консоли сервера от root:
#   sudo -u deploy git -C /opt/dizainimhome-src pull -q && bash /opt/dizainimhome-src/deploy/install_when_dns.sh
# Посмотреть, как идёт:  journalctl -u dizainimhome-install --no-pager | tail -20
set -euo pipefail

cat > /etc/systemd/system/dizainimhome-install.service <<'UNIT'
[Unit]
Description=Install dizainimhome.ru once DNS points to this server
After=network-online.target
[Service]
Type=oneshot
ExecStart=/bin/bash -c 'bash /opt/dizainimhome-src/deploy/add_site.sh && systemctl disable --now dizainimhome-install.timer && rm -f /etc/systemd/system/dizainimhome-install.timer /etc/systemd/system/dizainimhome-install.service && systemctl daemon-reload && echo "dizainimhome: установка завершена, повтор выключен"'
UNIT

cat > /etc/systemd/system/dizainimhome-install.timer <<'UNIT'
[Unit]
Description=Retry dizainimhome.ru install every 35 minutes
[Timer]
OnActiveSec=1min
OnUnitActiveSec=35min
Persistent=true
[Install]
WantedBy=timers.target
UNIT

systemctl daemon-reload
systemctl enable --now dizainimhome-install.timer
echo "Повтор установки включён: первая попытка через минуту, дальше каждые 35 минут."
echo "Проверить:  journalctl -u dizainimhome-install --no-pager | tail -20"
