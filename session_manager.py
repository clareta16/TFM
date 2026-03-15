# session_manager.py

import uuid

# In‑memory session store
# sessions = {
#     "U12345": {
#         "session_id": "AB123",
#         "turn": 3,
#         "messages": [...],
#         "last_timestamp": datetime,
#     }
# }
sessions = {}


def get_session(user_id):
    """
    Returns the session dict for a user.
    If it doesn't exist, create a new one.
    """
    if user_id not in sessions:
        sessions[user_id] = {
            "session_id": str(uuid.uuid4()),
            "turn": 0,
            "messages": [],
            "last_timestamp": None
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
