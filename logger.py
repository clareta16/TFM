# logger.py
import json
from datetime import datetime
import os

# Create logs folder if it doesn't exist
os.makedirs("logs", exist_ok=True)

def log_message(user_id, speaker, text, condition):
    log = {
        "timestamp": str(datetime.now()),
        "user": user_id,
        "speaker": speaker,
        "text": text,
        "condition": condition
    }

    with open(f"logs/{user_id}.json", "a") as f:
        f.write(json.dumps(log) + "\n")