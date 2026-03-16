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
from prompts import PUZZLE_PROMPT

# --------------------------
# PERSONALITY SELECTION
# --------------------------
SELECTED_PERSONALITY = "default"

conditions = {
    "default": DEFAULT,
    "aligned": ALIGNED,
    "inverted": INVERTED,
}

# --------------------------
# CLUE TRACKING (9–16)
# --------------------------
CLUE_IDS = ["9", "10", "11", "12", "13", "14", "15", "16"]


def extract_used_clues_from_reply(reply_text, already_used):
    """
    Detects which numbered clues (9–16) the bot has just used,
    assuming it references them with their number (e.g., '9-' or 'Clue 9').
    Adds any newly used clues to the list.
    """
    new_used = set(already_used)
    t = reply_text.lower()

    for cid in CLUE_IDS:
        # Look for patterns like "9-" or "clue 9" or "(9)"
        patterns = [
            rf"\b{cid}\s*-",          # "9-If the Snake..."
            rf"clue\s*{cid}\b",       # "Clue 9"
            rf"\({cid}\)",            # "(9)"
        ]
        for pat in patterns:
            if re.search(pat, t):
                new_used.add(cid)
                break

    return sorted(new_used, key=lambda x: int(x))


# --------------------------
# EXPERIMENT ID MAP
# --------------------------
ID_MAP_FILE = "id_map.json"

if os.path.exists(ID_MAP_FILE):
    with open(ID_MAP_FILE, "r") as f:
        id_map = json.load(f)
else:
    id_map = {}


def save_id_map():
    with open(ID_MAP_FILE, "w") as f:
        json.dump(id_map, f, indent=2)


def get_slack_display_name(client, user_id):
    result = client.users_info(user=user_id)
    return result["user"]["profile"]["display_name"]


def is_valid_experiment_id(name: str) -> bool:
    return bool(re.match(r"^[A-Z]{2}\d{3}$", name))


# --------------------------
# ENV + SLACK APP
# --------------------------
load_dotenv()

slack_bot_token = os.environ["SLACK_BOT_TOKEN"]
slack_app_token = os.environ["SLACK_APP_TOKEN"]

app = App(token=slack_bot_token)

active_channels = set()


# --------------------------
# MAIN MESSAGE HANDLER
# --------------------------
@app.event("message")
def handle_all_messages(body, say, logger):
    event = body.get("event", {})
    user_text = event.get("text")
    user_id = event.get("user")
    channel = event.get("channel")
    channel_type = event.get("channel_type")

    # Skip bot messages
    if "bot_id" in event:
        return

    # Skip empty messages
    if not user_text or not user_text.strip():
        return

    # --------------------------
    # EXPERIMENT ID VALIDATION
    # --------------------------
    if user_id not in id_map:
        raw_name = get_slack_display_name(app.client, user_id)
        clean_name = raw_name.strip().upper()
        clean_name = re.sub(r"[^A-Z0-9]", "", clean_name)

        if is_valid_experiment_id(clean_name):
            id_map[user_id] = clean_name
            save_id_map()
        else:
            say(
                "Your Slack *display name* must be your experiment ID in the format `AB123`.\n"
                f"I detected: `{raw_name}` → cleaned: `{clean_name}`"
            )
            return

    experiment_id = id_map[user_id]

    # --------------------------
    # CHANNEL ACTIVATION
    # --------------------------
    if channel_type == "channel":
        if "<@" in user_text:
            active_channels.add(channel)
        if channel not in active_channels:
            return

    logger.info(
        f"Message from {user_id} (ID {experiment_id}) in {channel_type}: {user_text}"
    )

    # --------------------------
    # SESSION SETUP
    # --------------------------
    session = get_session(user_id)

    if "turn" not in session:
        session["turn"] = 0
    if "session_id" not in session:
        session["session_id"] = experiment_id
    if "last_timestamp" not in session:
        session["last_timestamp"] = None
    if "used_clues" not in session:
        session["used_clues"] = []

    session["turn"] += 1
    turn = session["turn"]
    session_id = session["session_id"]
    used_clues = session["used_clues"]

    # --------------------------
    # BUILD SYSTEM PROMPT
    # --------------------------
    personality_block = conditions[SELECTED_PERSONALITY]

    # Add info about used clues so the bot does not repeat them
    if used_clues:
        used_str = ", ".join(used_clues)
        clue_memory_block = (
            "\n\nIMPORTANT:\n"
            f"- You have ALREADY shared clues with numbers: {used_str}.\n"
            "- Do NOT repeat those clues again.\n"
            "- When you share a new clue, make sure it is one of the remaining clues.\n"
        )
    else:
        clue_memory_block = (
            "\n\nIMPORTANT:\n"
            "- You have NOT shared any of your numbered clues (9–16) yet.\n"
            "- When you share a clue, use its number (e.g., '9- ...').\n"
            "- Do NOT repeat a clue number once you have used it.\n"
        )

    system_prompt = personality_block + "\n" + PUZZLE_PROMPT + clue_memory_block

    # --------------------------
    # BUILD CONVERSATION
    # --------------------------
    add_message(user_id, "user", user_text)
    conversation = session["messages"].copy()

    # --------------------------
    # GPT CALL
    # --------------------------
    try:
        bot_reply = ask_gpt(system_prompt, conversation)
    except Exception:
        say("Error:\n" + traceback.format_exc())
        return

    add_message(user_id, "assistant", bot_reply)

    # --------------------------
    # UPDATE USED CLUES
    # --------------------------
    session["used_clues"] = extract_used_clues_from_reply(
        bot_reply, session["used_clues"]
    )

    # --------------------------
    # LOGGING
    # --------------------------
    # User log
    log_message(
        user_id=f"{experiment_id}_user",
        speaker="user",
        text=user_text,
        condition=SELECTED_PERSONALITY,
        session=session,
        turn_number=turn,
        session_id=session_id,
    )

    # Bot log
    log_message(
        user_id=f"{experiment_id}_bot",
        speaker="bot",
        text=bot_reply,
        condition=SELECTED_PERSONALITY,
        session=session,
        turn_number=turn,
        session_id=session_id,
    )

    # --------------------------
    # SEND BOT REPLY
    # --------------------------
    say(bot_reply)


# --------------------------
# START APP
# --------------------------
if __name__ == "__main__":
    handler = SocketModeHandler(app, slack_app_token)
    handler.start()
