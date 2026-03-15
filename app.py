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
                f"Your Slack *display name* must be your experiment ID in the format `AB123`.\n"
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

    logger.info(f"Message from {user_id} (ID {experiment_id}) in {channel_type}: {user_text}")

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

    session["turn"] += 1
    turn = session["turn"]
    session_id = session["session_id"]

    # --------------------------
    # BUILD SYSTEM PROMPT
    # --------------------------
    personality_block = conditions[SELECTED_PERSONALITY]
    system_prompt = personality_block + "\n" + PUZZLE_PROMPT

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
    # LOGGING
    # --------------------------
    log_message(
        user_id=experiment_id,
        speaker="user",
        text=user_text,
        condition=SELECTED_PERSONALITY,
        session=session,
        turn_number=turn,
        session_id=session_id,
    )

    log_message(
        user_id=experiment_id,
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
