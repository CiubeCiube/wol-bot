#!/bin/bash

#Replace the placeholder with the actual project path

PROJECT_PATH="project directory"
LOG_FILE="/var/log/wol-bot.log"

source "$PROJECT_PATH/venv/bin/activate"

python "$PROJECT_PATH/main.py" >> "$LOG_FILE" 2>&1