#!/bin/bash
# Xstraem IPTV Home Server - Ubuntu setup
# Voer dit script uit in een terminal op je Ubuntu VM:
#   bash setup-server.sh

set -e

echo "=== Xstraem IPTV Server Setup ==="
echo ""

# 1. Installeer git en python3 (indien niet aanwezig)
echo "[1/3] Benodigdheden installeren..."
sudo apt update -qq
sudo apt install -y git python3 2>/dev/null

# 2. Download de speler
echo "[2/3] Xstraem downloaden..."
if [ -d "$HOME/xstraem" ]; then
    echo "   Map bestaat al — bijwerken..."
    cd "$HOME/xstraem"
    git pull
else
    git clone https://github.com/HoltenbronxNL/xstraem.git "$HOME/xstraem"
fi

# 3. Server starten
cd "$HOME/xstraem"
IP=$(hostname -I 2>/dev/null | awk '{print $1}')
echo ""
echo "[3/3] Klaar!"
echo ""
echo "  Start de server met:"
echo "    cd ~/xstraem && python3 -m http.server 8080"
echo ""
echo "  Open dan in je browser:"
echo "    http://$IP:8080"
echo ""
echo "  (Op de VM zelf: http://localhost:8080)"
echo ""
echo "=== Wil je dat de server automatisch start bij opstarten? ==="
echo "    Voer dan uit: sudo bash ~/xstraem/install-service.sh"
