# app.py
import os
import json
import re
import traceback
from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from gpt_client import ask_gpt
from session_manager import get_session, add_message
from logger import log_message
from personalities import DEFAULT, ALIGNED, INVERTED
# Import all the modular pieces from your new prompts.py
from prompts import (
    PUZZLE_PROMPT, INSTRUCTIONS, 
    INITIAL_GRID, COLORS, ITEMS, ANIMALS, CLUES
)

# --------------------------
# CONFIGURATION
# --------------------------
SELECTED_PERSONALITY = "default"
MAX_HISTORY_MESSAGES = 10  # Keeps the last 10 exchanges to prevent token overflow

conditions = {
    "default": DEFAULT,
    "aligned": ALIGNED,
    "inverted": INVERTED,
}

CLUE_IDS = ["9", "10", "11", "12", "13", "14", "15", "16"]

# --------------------------
# UTILS
# --------------------------
def extract_used_clues_from_reply(reply_text, already_used):
    new_used = set(already_used)
    t = reply_text.lower()
    for cid in CLUE_IDS:
        patterns = [rf"\b{cid}\s*-", rf"clue\s*{cid}\b", rf"\({cid}\)"]
        for pat in patterns:
            if re.search(pat, t):
                new_used.add(cid)
                break
    return sorted(new_used, key=lambda x: int(x))

# --------------------------
# ENV + SLACK APP
# --------------------------
load_dotenv()
app = App(token=os.environ["SLACK_BOT_TOKEN"])

# --------------------------
# MAIN MESSAGE HANDLER
# --------------------------
@app.event("message")
def handle_all_messages(body, say, logger):
    event = body.get("event", {})
    user_text = event.get("text")
    user_id = event.get("user")
    channel = event.get("channel")
    
    if "bot_id" in event or not user_text:
        return

    # --------------------------
    # SESSION & EXPERIMENT ID
    # --------------------------
    session = get_session(user_id)
    experiment_id = session.get("session_id", "UNKNOWN")

    # Initialize session keys
    if "turn" not in session: session["turn"] = 0
    if "used_clues" not in session: session["used_clues"] = []
    
    session["turn"] += 1
    
    # --------------------------
    # 1. BUILD MODULAR SYSTEM PROMPT
    # --------------------------
    # This uses the .format() method you and your teacher discussed
    formatted_puzzle = PUZZLE_PROMPT.format(
    INITIAL_GRID=INITIAL_GRID,
    COLORS=COLORS,
    ITEMS=ITEMS,
    ANIMALS=ANIMALS,
    INSTRUCTIONS=INSTRUCTIONS,
    CLUES=CLUES
    )

    # Add dynamic clue memory
    used_clues = session["used_clues"]
    clue_memory = (
        "\nALREADY SHARED CLUES:\n"
        + (", ".join(used_clues) if used_clues else "None")
        + "\nDo not repeat these clues."
    )    
    # Final System Prompt
    system_prompt = (
    conditions[SELECTED_PERSONALITY]
    + "\n\n"
    + formatted_puzzle
    + "\n\n"
    + clue_memory
)

    # --------------------------
    # 2. CONTEXT MANAGEMENT (Trimming)
    # --------------------------
    add_message(user_id, "user", user_text)
    
    # Keep only the last N messages to ensure Chain-of-Thought has room to 'breathe'
    full_history = session["messages"]
    if len(full_history) > MAX_HISTORY_MESSAGES:
        # Always keep the first message if it's an intro, otherwise slice
        trimmed_conversation = full_history[-MAX_HISTORY_MESSAGES:]
    else:
        trimmed_conversation = full_history

    # --------------------------
    # 3. GPT CALL & LOGGING
    # --------------------------
    try:
        bot_reply = ask_gpt(system_prompt, trimmed_conversation)
        add_message(user_id, "assistant", bot_reply)
        
        # Track used clues via Regex
        session["used_clues"] = extract_used_clues_from_reply(bot_reply, session["used_clues"])

        # Logging (Simplified for example)
        log_message(
            user_id=f"{experiment_id}_user",
            speaker="user",
            text=user_text,
            condition=SELECTED_PERSONALITY,  # <--- Added this
            session=session,                 # <--- Added this
            turn_number=session["turn"],
            session_id=experiment_id,
        )

        
        # Bot log (Line 125)
        log_message(
            user_id=f"{experiment_id}_bot",
            speaker="bot",
            text=bot_reply,
            condition=SELECTED_PERSONALITY,  # <--- Added this
            session=session,                 # <--- Added this
            turn_number=session["turn"],
            session_id=experiment_id,
        )
        say(bot_reply)

    except Exception:
        logger.error(traceback.format_exc())
        say("I encountered a logical error. Please try again.")

if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()