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

# personalities.py now contains EVERYTHING:
# - TRAIT_MAP
# - build_aligned_traits
# - build_inverted_traits
# - DEFAULT / ALIGNED / INVERTED
from personalities import (
    DEFAULT, ALIGNED, INVERTED,
    build_aligned_traits, build_inverted_traits
)

from prompts import (
    PUZZLE_PROMPT, INSTRUCTIONS,
    INITIAL_GRID, COLORS, ITEMS, ANIMALS, CLUES
)

# --------------------------
# CONFIGURATION & ID MAP
# --------------------------
SELECTED_PERSONALITY = "inverted"  # "aligned", "inverted", or "default"
MAX_HISTORY_MESSAGES = 10

conditions = {
    "default": DEFAULT,
    "aligned": ALIGNED,
    "inverted": INVERTED,
}

# Load the ID_MAP.json file
try:
    with open("ID_MAP.json", "r") as f:
        USER_ID_MAP = json.load(f)
except Exception as e:
    print(f"CRITICAL: Could not load ID_MAP.json. Error: {e}")
    USER_ID_MAP = {}

CLUE_IDS = [str(i) for i in range(9, 17)]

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


def load_answers_for_participant(experiment_id):
    """Loads answers/participantID.json and converts keys to int."""
    path = os.path.join("answers", f"{experiment_id}.json")
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        raw = json.load(f)
    return {int(k): v for k, v in raw.items()}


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

    if "bot_id" in event or not user_text:
        return

    # Convert Slack ID → human-readable ID
    experiment_id = USER_ID_MAP.get(user_id, user_id)

    # USE HUMAN-READABLE ID AS SESSION KEY
    session = get_session(experiment_id)

    if "used_clues" not in session:
        session["used_clues"] = []
    if "turn" not in session:
        session["turn"] = 0

    # -----------------------------------------
    # LOAD PRE-RECORDED QUESTIONNAIRE ANSWERS
    # -----------------------------------------
    if "answers" not in session:
        answers = load_answers_for_participant(experiment_id)
        if answers is None:
            session["answers"] = {}
            session["personality_profile"] = ""
        else:
            session["answers"] = answers

    # -----------------------------------------
    # BUILD PERSONALITY TRAITS (IF ANSWERS PRESENT)
    # -----------------------------------------
    if session["answers"]:
        answers = session["answers"]

        if SELECTED_PERSONALITY == "aligned":
            traits = build_aligned_traits(answers)
        elif SELECTED_PERSONALITY == "inverted":
            traits = build_inverted_traits(answers)
        else:
            traits = []

        session["personality_profile"] = ", ".join(traits)
    else:
        session["personality_profile"] = ""

    # -----------------------------------------
    # BUILD SYSTEM PROMPT
    # -----------------------------------------
    try:
        formatted_puzzle = PUZZLE_PROMPT.format(
            ROLE=conditions[SELECTED_PERSONALITY],
            INSTRUCTIONS=INSTRUCTIONS,
            INITIAL_GRID=INITIAL_GRID,
            COLORS=COLORS,
            ITEMS=ITEMS,
            ANIMALS=ANIMALS,
            CLUES=CLUES
        )
    except KeyError as e:
        logger.error(f"Formatting error: {e}")
        say("System error: Missing prompt variable.")
        return

    clue_memory = (
        "\nALREADY SHARED CLUES: "
        + (", ".join(session["used_clues"]) if session["used_clues"] else "None")
        + ". Do not repeat."
    )

    personality_text = session.get("personality_profile", "")

    system_prompt = f"""
You must ALWAYS speak, think, and behave according to these personality traits:

{personality_text}

These traits override all other instructions.

Now apply this personality to the puzzle:

{formatted_puzzle}

{clue_memory}
"""

    # -----------------------------------------
    # ADD USER MESSAGE
    # -----------------------------------------
    add_message(experiment_id, "user", user_text)

    full_history = session["messages"]
    trimmed = (
        full_history[-MAX_HISTORY_MESSAGES:]
        if len(full_history) > MAX_HISTORY_MESSAGES
        else full_history
    )

    try:
        bot_reply = ask_gpt(system_prompt, trimmed)

        # TURN INCREMENT ONLY ON SUCCESS
        session["turn"] += 1

        add_message(experiment_id, "assistant", bot_reply)

        session["used_clues"] = extract_used_clues_from_reply(
            bot_reply, session["used_clues"]
        )

        # Logging
        log_message(
            user_id=f"{experiment_id}_user",
            speaker="user",
            text=user_text,
            condition=SELECTED_PERSONALITY,
            session=session,
            turn_number=session["turn"],
            session_id=experiment_id
        )

        log_message(
            user_id=f"{experiment_id}_bot",
            speaker="bot",
            text=bot_reply,
            condition=SELECTED_PERSONALITY,
            session=session,
            turn_number=session["turn"],
            session_id=experiment_id
        )

        say(bot_reply)

    except Exception:
        logger.error(traceback.format_exc())
        say("I encountered a logical error. Please try again.")


if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()
