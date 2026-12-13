import csv
from datetime import datetime
import json
import os
import sqlite3 as sql3
import subprocess
import sys
import time
import threading

run = True

# Watch stdin for EOF so the GUI can stop this logger cleanly on exit.
def watch_frontend():
    global run
    sys.stdin.read()
    run = False

# Daemon thread exits automatically if the main loop stops first.
threading.Thread(target=watch_frontend, daemon=True).start()

f = open("Data.csv" , "a",newline="",encoding="utf-8")
writer = csv.writer(f)

db = sql3.connect("data.db")
db.execute("""CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT,
    status TEXT, temp INTEGER, fan_pct INTEGER)""")
db.commit()

# Write the CSV header only when creating a new empty file.
if os.path.getsize("Data.csv") == 0:
    writer.writerow(["time","status", "temp", "fan_pct"])

error_count = 0

try:
    while run:
        job = subprocess.run(["read.exe"], capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)

        if job.returncode != 0:
            print("Error ",job.stderr," Unable to read temperature")
            error_count += 1

            # Stop monitoring after 10 consecutive sensor failures.
            if error_count >= 10:
                print("Too many errors, Exiting Program")
                sys.exit(1)
            time.sleep(2)
            continue
        error_count = 0

        data = json.loads(job.stdout)

        # Build a log entry using a local-timezone ISO timestamp.
        row = [datetime.now().astimezone().isoformat(timespec="seconds")
               ,data["status"], data["temp"], data["fan_pct"]]
        print(row)

        db.execute("INSERT INTO logs (timestamp, status, temp, fan_pct) VALUES (?,?,?,?)",row)
        db.commit()
        writer.writerow(row)
        f.flush()

        time.sleep(2)
except KeyboardInterrupt:
    print("Stopped")

# Always close database and file handles on exit.
finally:
    db.close()
    f.close()
