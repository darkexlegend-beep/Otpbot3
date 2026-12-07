#!/bin/bash
cd /home/neo/otp
while true; do
    echo "[$(date)] Starting OTP Panel Bot..." >> /home/neo/otp/bot.log
    python3 -u /home/neo/otp/start_bot.py >> /home/neo/otp/bot.log 2>&1
    echo "[$(date)] Bot exited with code $?. Restarting in 3 seconds..." >> /home/neo/otp/bot.log
    sleep 3
done
