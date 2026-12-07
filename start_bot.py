#!/usr/bin/env python3
import sys
import os
import time
import resource

try:
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    resource.setrlimit(resource.RLIMIT_NOFILE, (min(65536, hard), hard))
except Exception:
    pass

BOT_DIR = os.path.dirname(os.path.abspath(__file__))
PID_FILE = os.path.join(BOT_DIR, "bot.pid")

with open(PID_FILE, "w") as f:
    f.write(str(os.getpid()) + "\n")

sys.path.insert(0, BOT_DIR)
os.chdir(BOT_DIR)

from otppanel import main

if __name__ == "__main__":
    while True:
        try:
            with open(PID_FILE, "w") as f:
                f.write(str(os.getpid()) + "\n")
            main()
            print("[Watchdog] Bot main() exited. Restarting in 3 seconds...", flush=True)
            time.sleep(3)
        except KeyboardInterrupt:
            print("[Watchdog] Bot stopped by user.", flush=True)
            break
        except SystemExit:
            print("[Watchdog] Bot SystemExit received. Restarting in 3 seconds...", flush=True)
            time.sleep(3)
        except Exception as e:
            print(f"[Watchdog] Bot crashed with: {e}. Auto-restarting in 3 seconds...", flush=True)
            time.sleep(3)
