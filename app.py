import os
import random
import traceback
from dotenv import load_dotenv

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from gpt_client import ask_gpt
from session_manager import get_session, add_message
from logger import log_message
from personalities import DEFAULT, ALIGNED, INVERTED
from prompts import PUZZLE_PROMPT

load_dotenv()

slack_bot_token = os.environ["SLACK_BOT_TOKEN"]
slack_app_token = os.environ["SLACK_APP_TOKEN"]

app = App(token=slack_bot_token)

conditions = {
    "default": DEFAULT,
    "aligned": ALIGNED,
    "inverted": INVERTED
}
user_conditions = {}

# Track which channels are “activated”
active_channels = set()


# --------------------------
# ONE HANDLER FOR EVERYTHING
# --------------------------
@app.event("message")
def handle_all_messages(body, say, logger):
    print("🔥 EVENT RECEIVED:", body)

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
    # DM LOGIC (always respond)
    # --------------------------
    if channel_type == "im":
        logger.info(f"DM from {user_id}: {user_text}")

        if user_id not in user_conditions:
            user_conditions[user_id] = random.choice(list(conditions.keys()))
        condition = user_conditions[user_id]

        system_prompt = conditions[condition] + PUZZLE_PROMPT
        session = get_session(user_id)

        add_message(user_id, "user", user_text)

        used = session["revealed_clues"]
        unused_clues = [c for c in range(1, 9) if c not in used]

        conversation = session["messages"].copy()
        if unused_clues:
            reminder = f"Only reveal clues that have not yet been discussed: {unused_clues}"
            conversation.append({"role": "system", "content": reminder})

        try:
            bot_reply = ask_gpt(system_prompt, conversation)
        except Exception:
            say("Error:\n" + traceback.format_exc())
            return

        add_message(user_id, "assistant", bot_reply)
        log_message(user_id, "user", user_text, condition)
        log_message(user_id, "bot", bot_reply, condition)

        say(bot_reply)
        return

    # --------------------------
    # CHANNEL LOGIC
    # --------------------------
    if channel_type == "channel":

        # If user mentions the bot, activate the channel
        if "<@" in user_text:
            active_channels.add(channel)

        # If channel not activated yet, ignore
        if channel not in active_channels:
            return

        logger.info(f"Channel message from {user_id}: {user_text}")

        if user_id not in user_conditions:
            user_conditions[user_id] = random.choice(list(conditions.keys()))
        condition = user_conditions[user_id]

        system_prompt = conditions[condition] + PUZZLE_PROMPT
        session = get_session(user_id)

        add_message(user_id, "user", user_text)

        used = session["revealed_clues"]
        unused_clues = [c for c in range(1, 9) if c not in used]

        conversation = session["messages"].copy()
        if unused_clues:
            reminder = f"Only reveal clues that have not yet been discussed: {unused_clues}"
            conversation.append({"role": "system", "content": reminder})

        try:
            bot_reply = ask_gpt(system_prompt, conversation)
        except Exception:
            say("Error:\n" + traceback.format_exc())
            return

        add_message(user_id, "assistant", bot_reply)
        log_message(user_id, "user", user_text, condition)
        log_message(user_id, "bot", bot_reply, condition)

        say(bot_reply)


if __name__ == "__main__":
    handler = SocketModeHandler(app, slack_app_token)
    handler.start()


