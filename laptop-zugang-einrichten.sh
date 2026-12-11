#!/bin/bash
# laptop-zugang-einrichten.sh — auf dem Linux-Laptop (Fedora, Benutzer g) ausführen, einmal.
# Macht den Laptop vom Server «dev» aus per SSH erreichbar, ohne offenen Port nach aussen:
#   - sshd an, nur mit Schlüssel (keine Passwort-Anmeldung)
#   - Schlüssel von dev in ~/.ssh/authorized_keys (dev nutzt das Schlüsselpaar g@fedora des Laptops)
#   - Benutzerdienst laptop-tunnel: hält einen Rückkanal zu find-jobs-lauf offen
#     (dort 127.0.0.1:2222 -> Laptop:22), startet neu nach Abbruch, läuft auch ohne Anmeldung (linger)
# Auf dev dann: ssh laptop (Eintrag in ~/.ssh/config mit ProxyJump über find-jobs-lauf).
# Der Rückkanal-Port lauscht auf find-jobs-lauf nur auf localhost; anmelden kann sich nur, wer den Schlüssel von dev hat.
set -euo pipefail
SPRUNG=${SPRUNG:-debian@195.15.207.249}
PORT=${PORT:-2222}
DEV_SCHLUESSEL='ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIBCB22TjgiTLejvaTWjx1YCeqLxlwraydP3n5zwCkCY5 g@fedora'

[[ $(id -un) != root ]] || { echo "Als normaler Benutzer starten, nicht mit sudo" >&2; exit 1; }

echo "1/4 sshd"
rpm -q openssh-server >/dev/null || sudo dnf install -y openssh-server
sudo install -m 644 /dev/stdin /etc/ssh/sshd_config.d/10-nur-schluessel.conf <<'EOF'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
EOF
sudo systemctl enable --now sshd
sudo systemctl reload sshd

echo "2/4 Schlüssel von dev"
mkdir -p ~/.ssh && chmod 700 ~/.ssh
touch ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys
grep -qF "$DEV_SCHLUESSEL" ~/.ssh/authorized_keys || echo "$DEV_SCHLUESSEL" >> ~/.ssh/authorized_keys

echo "3/4 Verbindung zu $SPRUNG"
ssh -o BatchMode=yes -o ConnectTimeout=10 "$SPRUNG" true \
    || { echo "Kein Schlüssel-Login auf $SPRUNG von hier; erst das klären" >&2; exit 1; }

echo "4/4 Dienst laptop-tunnel"
mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/laptop-tunnel.service <<EOF
[Unit]
Description=Rückkanal zu find-jobs-lauf (dev erreicht den Laptop per ssh laptop)
After=network-online.target

[Service]
ExecStart=/usr/bin/ssh -N -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -R 127.0.0.1:$PORT:localhost:22 $SPRUNG
Restart=always
RestartSec=30

[Install]
WantedBy=default.target
EOF
sudo loginctl enable-linger "$(id -un)"
systemctl --user daemon-reload
systemctl --user enable --now laptop-tunnel
sleep 3
systemctl --user is-active laptop-tunnel
echo "Fertig. Auf dev prüfen: ssh laptop hostname"
