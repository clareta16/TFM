# logger.py
import json
from datetime import datetime
import os
import re

os.makedirs("logs", exist_ok=True)

# ---------------------------------------------------------
# Remove the grid even if NOT wrapped in backticks
# ---------------------------------------------------------
def remove_grid(text):
    """
    Removes the Zebra Puzzle grid from the message, even if it is plain text.
    Detects the grid by structure, not formatting.
    """
    grid_pattern = (
        r"House:\s*A\s*B\s*C\s*D\s*E.*?"
        r"Animal:.*?(?=\n\n|\Z)"
    )
    return re.sub(grid_pattern, "", text, flags=re.DOTALL)


def count_characters_excluding_grid(text):
    cleaned = remove_grid(text)
    return len(cleaned)


# ---------------------------------------------------------
# Main logging function
# ---------------------------------------------------------
def log_message(
    user_id,
    speaker,
    text,
    condition,
    session,
    turn_number=None,
    session_id=None
):
    timestamp = datetime.now()

    # Compute latency BEFORE updating last_timestamp
    last_ts = session.get("last_timestamp")
    response_latency = None if last_ts is None else (timestamp - last_ts).total_seconds()

    # Update last_timestamp for next turn
    session["last_timestamp"] = timestamp

    # Structural metrics
    word_count = len(text.split())
    sentence_count = text.count(".") + text.count("!") + text.count("?")
    question_count = text.count("?")
    exclamation_count = text.count("!")

    # Character count excluding the grid
    char_count = count_characters_excluding_grid(text)

    # Lowercase text once
    t = text.lower()

    explanatory_words = [
        "because", "so ", "therefore", "thus",
        "maybe", "might", "possibly", "could",
        "must", "definitely", "should", "think",
        "thinking", "guess", "suppose", "since",
        "assume", "indicate", "show", "conclude",
        "conclusion", "hypothesis", "idea", "suggest",
        "suggestion", "deduce", "deduction",
        "infer", "inference", "otherwise", "based on",
        "according to"
    ]

    team_words = [
        "we ", "let's", "together", "agree",
        "disagree", "okay", "sure", "team", "peer",
        "partner", "collaborate", "cooperate", "help",
        "goal", "mutual", "our"
    ]

    explanatory_count = sum(t.count(w) for w in explanatory_words)
    team_count = sum(t.count(w) for w in team_words)

    log = {
        "timestamp": timestamp.isoformat(),
        "user_id": user_id,
        "session_id": session_id,
        "turn_number": turn_number,
        "speaker": speaker,
        "text": text,
        "condition": condition,
        "response_latency": response_latency,
        "word_count": word_count,
        "sentence_count": sentence_count,
        "question_count": question_count,
        "exclamation_count": exclamation_count,
        "explanatory_count": explanatory_count,
        "team_count": team_count,
        "char_count": char_count
    }

    # Write to file
    with open(f"logs/{user_id}.json", "a", encoding="utf-8") as f:
        f.write(json.dumps(log) + "\n")

    return log
