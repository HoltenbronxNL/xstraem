#!/bin/bash
# Installeer Xstraem als systemd-service (auto-start bij opstarten VM)

SERVICE_NAME="xstraem"
SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"

echo "=== Xstraem auto-start service installeren ==="

sudo tee "$SERVICE_FILE" > /dev/null <<EOF
[Unit]
Description=Xstraem IPTV Home Server
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$HOME/xstraem
ExecStart=/usr/bin/python3 -m http.server 8080
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable "$SERVICE_NAME"
sudo systemctl start "$SERVICE_NAME"

sleep 1
IP=$(hostname -I 2>/dev/null | awk '{print $1}')
echo ""
echo "  ✓ Service geïnstalleerd en gestart"
echo "  ✓ Server draait op http://${IP}:8080"
echo ""
echo "  Beheer commando's:"
echo "    sudo systemctl status xstraem   # status bekijken"
echo "    sudo systemctl stop xstraem     # stoppen"
echo "    sudo systemctl restart xstraem  # herstarten"
