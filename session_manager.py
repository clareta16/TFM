# session_manager.py

# In‑memory session store
# sessions = {
#     "DS243": {
#         "turn": 3,
#         "messages": [...],
#         "last_timestamp": datetime,
#         "stats": {...}
#     }
# }
sessions = {}


def get_session(user_id):
    """
    Returns the session dict for a user.
    If it doesn't exist, create a new one.
    user_id here is the human-readable ID (e.g., DS243).
    """
    if user_id not in sessions:
        sessions[user_id] = {
            "turn": 0,
            "messages": [],
            "last_timestamp": None,
            "stats": {}
        }
    return sessions[user_id]


def save_session(user_id, session):
    """
    Saves the session back into the store.
    """
    sessions[user_id] = session


def add_message(user_id, role, content):
    """
    Adds a message to the user's conversation history.
    role = "user" or "assistant"
    """
    session = get_session(user_id)
    session["messages"].append({"role": role, "content": content})
    save_session(user_id, session)
