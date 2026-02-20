#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="/tmp/telegram_daemon.log"

# Kill any existing instance
pkill -f telegram_daemon.py 2>/dev/null
sleep 1

echo "[$(date)] Starting telegram daemon..." | tee -a "$LOG_FILE"

TELEGRAM_BOT_TOKEN="" \
TELEGRAM_CHAT_ID="" \
python3 -u "$SCRIPT_DIR/telegram_daemon.py" >> "$LOG_FILE" 2>&1 &

PID=$!
echo "[$(date)] Started with PID $PID" | tee -a "$LOG_FILE"
echo "Logs: tail -f $LOG_FILE"
