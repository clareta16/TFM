# logger.py
import json
import os
import re
from datetime import datetime

os.makedirs("logs", exist_ok=True)

# Stores only STATS snapshots to avoid memory bloat
active_sessions = {}  # {session_id: stats_dict}


def remove_grid(text):
    """Remove the grid and all newline characters for clean metrics."""
    # Remove the grid block
    grid_pattern = r"House:.*?Animal:.*?(?=\n\n|\Z)"
    cleaned = re.sub(grid_pattern, "", text, flags=re.DOTALL)

    # Replace all newline characters with a single space
    cleaned = cleaned.replace("\n", " ")

    # Collapse multiple spaces into one
    cleaned = re.sub(r"\s+", " ", cleaned)

    return cleaned.strip()



def analyze_linguistics(text):
    t = text.lower()

    explanatory_words = [
        "because", "so", "therefore", "thus", "maybe", "might", "possibly",
        "could", "must", "definitely", "should", "think", "thinking", "guess",
        "since", "assume", "indicate", "show", "conclude", "deduce", "infer",
        "otherwise", "based on", "according to"
    ]

    team_words = [
        "we", "we're", "let's", "together", "agree", "disagree", "okay", "sure",
        "team", "peer", "partner", "collaborate", "cooperate", "help", "our"
    ]

    def count_phrases(words):
        total = 0
        for w in words:
            pattern = r"\b" + re.escape(w) + r"\b"
            total += len(re.findall(pattern, t))
        return total

    return {
        "expl": count_phrases(explanatory_words),
        "team": count_phrases(team_words),
    }


def format_latency(seconds):
    if not seconds:
        return "00:00"
    m = int(seconds // 60)
    s = int(seconds % 60)
    return f"{m:02d}:{s:02d}"


def log_message(user_id, speaker, text, condition, session, turn_number, session_id):
    timestamp = datetime.now()

    # -------------------------
    # LATENCY LOGIC
    # -------------------------
    # USER latency = time since last bot message
    # BOT latency = always "00:00"
    last_ts = session.get("last_timestamp")

    if speaker == "user" and last_ts:
        raw_latency = (timestamp - last_ts).total_seconds()
    else:
        raw_latency = 0

    # Always update timestamp after each message
    session["last_timestamp"] = timestamp

    # Clean text
    cleaned_text = remove_grid(text) if speaker == "bot" else text

    # -------------------------
    # INIT STATS
    # -------------------------
    if "stats" not in session or not session["stats"]:
        session["stats"] = {
            "user": {
                "chars": 0,
                "sentences": 0,
                "exclamations": 0,
                "questions": 0,
                "team": 0,
                "expl": 0,
            },
            "bot": {
                "chars": 0,
                "sentences": 0,
                "exclamations": 0,
                "questions": 0,
                "team": 0,
                "expl": 0,
            },
            "condition": condition,
            "total_turns": 0,
        }

    active_sessions[session_id] = session["stats"]

    # -------------------------
    # UPDATE METRICS
    # -------------------------
    ling = analyze_linguistics(cleaned_text)
    s = session["stats"][speaker]

    s["chars"] += len(cleaned_text)

    normalized = cleaned_text.replace("...", ".")
    s["sentences"] += normalized.count(".") + normalized.count("!")

    s["exclamations"] += cleaned_text.count("!")
    s["questions"] += cleaned_text.count("?")
    s["team"] += ling["team"]
    s["expl"] += ling["expl"]

    session["stats"]["total_turns"] = turn_number

    # -------------------------
    # WRITE TURN LOG
    # -------------------------
    log_entry = {
        "turn": turn_number,
        "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "latency": format_latency(raw_latency),
        "speaker": speaker,
        "text_content": cleaned_text,
    }

    filename = f"logs/{session_id}.json"

    data = []
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except:
                data = []

    data.append(log_entry)

    # -------------------------
    # ALWAYS WRITE FINAL REPORT
    # -------------------------
    summary = {"FINAL_SESSION_REPORT": session["stats"]}

    # Remove old summary
    data = [d for d in data if "FINAL_SESSION_REPORT" not in d]
    data.append(summary)

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    return log_entry


