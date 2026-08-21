#!/bin/bash
if pgrep -f "wol-main.py" > /dev/null; then
    echo "PocketWoLBot is already running."
else
    read -p "Launch PocketWoLBot? [y/n] " answer
    if [ "$answer" = "y" ]; then
        /home/casa/wol-bot/python-env/venv/bin/python3 /home/casa/wol-bot/wol-main.py
    fi
fi