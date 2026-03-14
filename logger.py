# logger.py
import json
from datetime import datetime
import os
import uuid

# Create logs folder if it doesn't exist
os.makedirs("logs", exist_ok=True)

def log_message(
    user_id,
    speaker,
    text,
    condition,
    grid=None,
    clue_used=None,
    turn_number=None,
    session_id=None
):
    log = {
        "timestamp": datetime.now().isoformat(),
        "user_id": user_id,
        "session_id": session_id,
        "turn_number": turn_number,
        "speaker": speaker,
        "text": text,
        "condition": condition,
        "grid": grid,
        "clue_used": clue_used
    }

    with open(f"logs/{user_id}.json", "a", encoding="utf-8") as f:
        f.write(json.dumps(log) + "\n")
