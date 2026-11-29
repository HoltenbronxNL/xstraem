#!/bin/bash
# Xstraem - dubbelklik om te installeren in Ubuntu VM
echo "Xstraem IPTV Server installeren..."
if [ -d /mnt/hgfs/xstraem ]; then
  DIR=/mnt/hgfs/xstraem
elif [ -d /media/sf_xstraem ]; then
  DIR=/media/sf_xstraem
else
  echo "Gedeelde map niet gevonden."
  echo "Controleer of VMware Tools is geinstalleerd: sudo apt install open-vm-tools"
  read -p "Druk Enter om te sluiten..."
  exit 1
fi
mkdir -p ~/xstraem
cp -r "$DIR"/* ~/xstraem/
cd ~/xstraem
python3 -m http.server 8080 &
echo ""
echo "Xstraem draait op http://localhost:8080"
echo "Vanaf andere apparaten: http://$(hostname -I | awk '{print $1}'):8080"
echo ""
read -p "Druk Enter om dit venster te sluiten (server blijft draaien)..."
