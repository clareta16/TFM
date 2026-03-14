import os
import random
import traceback
import json
import re
from dotenv import load_dotenv

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from gpt_client import ask_gpt
from session_manager import get_session, add_message
from logger import log_message
from personalities import DEFAULT, ALIGNED, INVERTED
from prompts import PUZZLE_PROMPT

# --------------------------
# ID MAP (Slack ID -> Experiment ID)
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
# ENV + APP
# --------------------------
load_dotenv()

slack_bot_token = os.environ["SLACK_BOT_TOKEN"]
slack_app_token = os.environ["SLACK_APP_TOKEN"]

app = App(token=slack_bot_token)

conditions = {
    "default": DEFAULT,
    "aligned": ALIGNED,
    "inverted": INVERTED,
}
user_conditions = {}

active_channels = set()


# --------------------------
# Helper: extract clue id
# --------------------------
def extract_clue_id_from_reply(reply: str):
    m = re.search(r"[Cc]lue\s+([1-9])", reply)
    if m:
        return int(m.group(1))
    return None


# --------------------------
# MAIN HANDLER
# --------------------------
@app.event("message")
def handle_all_messages(body, say, logger):
    event = body.get("event", {})
    user_text = event.get("text")
    user_id = event.get("user")
    channel = event.get("channel")
    channel_type = event.get("channel_type")


    # RESET COMMAND
    if user_text.strip().lower() == "reset777":
        session = get_session(user_id)
        session.clear()
        session["messages"] = []
        session["turn"] = 0
        session["grid"] = None
        session["session_id"] = id_map.get(user_id, "UNKNOWN")
        session["revealed_clues"] = []
        say("Session reset.")
        return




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
            # Silent: do NOT send confirmation
        else:
            say(
                f"Your Slack *display name* must be your experiment ID in the format `AB123`.\n"
                f"I detected: `{raw_name}` → cleaned: `{clean_name}`"
            )
            return

    experiment_id = id_map[user_id]

    # --------------------------
    # DM LOGIC
    # --------------------------
    if channel_type == "im":
        logger.info(f"DM from {user_id} (ID {experiment_id}): {user_text}")

        if user_id not in user_conditions:
            user_conditions[user_id] = random.choice(list(conditions.keys()))
        condition = user_conditions[user_id]

        system_prompt = conditions[condition] + PUZZLE_PROMPT
        session = get_session(user_id)

        if "turn" not in session:
            session["turn"] = 0
        if "grid" not in session:
            session["grid"] = None
        if "session_id" not in session:
            session["session_id"] = f"{experiment_id}"

        session["turn"] += 1
        current_grid = session["grid"]
        turn = session["turn"]
        session_id = session["session_id"]

        add_message(user_id, "user", user_text)

        used = session.get("revealed_clues", [])
        unused_clues = [c for c in range(1, 9) if c not in used]

        conversation = session["messages"].copy()
        if unused_clues:
            conversation.append({
                "role": "system",
                "content": f"Only reveal clues that have not yet been discussed: {unused_clues}"
            })

        try:
            bot_reply = ask_gpt(system_prompt, conversation)
        except Exception:
            say("Error:\n" + traceback.format_exc())
            return

        add_message(user_id, "assistant", bot_reply)

        clue_shared_by_bot = extract_clue_id_from_reply(bot_reply)

        log_message(
            user_id=experiment_id,
            speaker="user",
            text=user_text,
            condition=condition,
            grid=current_grid,
            clue_used=None,
            turn_number=turn,
            session_id=session_id,
        )

        log_message(
            user_id=experiment_id,
            speaker="bot",
            text=bot_reply,
            condition=condition,
            grid=current_grid,
            clue_used=clue_shared_by_bot,
            turn_number=turn,
            session_id=session_id,
        )

        say(bot_reply)
        return

    # --------------------------
    # CHANNEL LOGIC
    # --------------------------
    if channel_type == "channel":
        if "<@" in user_text:
            active_channels.add(channel)

        if channel not in active_channels:
            return

        logger.info(f"Channel message from {user_id} (ID {experiment_id}): {user_text}")

        if user_id not in user_conditions:
            user_conditions[user_id] = random.choice(list(conditions.keys()))
        condition = user_conditions[user_id]

        system_prompt = conditions[condition] + PUZZLE_PROMPT
        session = get_session(user_id)

        if "turn" not in session:
            session["turn"] = 0
        if "grid" not in session:
            session["grid"] = None
        if "session_id" not in session:
            session["session_id"] = f"{experiment_id}"

        session["turn"] += 1
        current_grid = session["grid"]
        turn = session["turn"]
        session_id = session["session_id"]

        add_message(user_id, "user", user_text)

        used = session.get("revealed_clues", [])
        unused_clues = [c for c in range(1, 9) if c not in used]

        conversation = session["messages"].copy()
        if unused_clues:
            conversation.append({
                "role": "system",
                "content": f"Only reveal clues that have not yet been discussed: {unused_clues}"
            })

        try:
            bot_reply = ask_gpt(system_prompt, conversation)
        except Exception:
            say("Error:\n" + traceback.format_exc())
            return

        add_message(user_id, "assistant", bot_reply)
        clue_shared_by_bot = extract_clue_id_from_reply(bot_reply)

        log_message(
            user_id=experiment_id,
            speaker="user",
            text=user_text,
            condition=condition,
            grid=current_grid,
            clue_used=None,
            turn_number=turn,
            session_id=session_id,
        )

        log_message(
            user_id=experiment_id,
            speaker="bot",
            text=bot_reply,
            condition=condition,
            grid=current_grid,
            clue_used=clue_shared_by_bot,
            turn_number=turn,
            session_id=session_id,
        )

        say(bot_reply)


if __name__ == "__main__":
    handler = SocketModeHandler(app, slack_app_token)
    handler.start()


