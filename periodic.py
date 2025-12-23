from apscheduler.schedulers.background import BackgroundScheduler
from agent import get_response

import os
import time

INPUT_DIR = "ResumeFolder"
LAST_SEEN = {}

def periodic_scan():
    print("[SCHEDULER] Running periodic scan")

    for filename in os.listdir(INPUT_DIR):
        file_path = os.path.join(INPUT_DIR, filename)

        if not file_path.lower().endswith((".pdf", ".docx", ".jpg")):
            continue

        mtime = os.path.getmtime(file_path)
        last_mtime = LAST_SEEN.get(file_path)

        if last_mtime is None or mtime > last_mtime:
            LAST_SEEN[file_path] = mtime
            get_response(file_path)

periodic_scan()