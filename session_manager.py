# session_manager.py

import uuid

# In‑memory session store
# Structure:
# sessions = {
#     "U12345": {
#         "session_id": "AB123",
#         "turn": 3,
#         "grid": {...},
#         "messages": [...],
#         "revealed_clues": [1, 3],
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
            "session_id": str(uuid.uuid4()),   # overwritten later by experiment ID
            "turn": 0,
            "grid": None,
            "messages": [],
            "revealed_clues": []
        }
    return sessions[user_id]


def save_session(user_id, session):
    """
    Saves the session back into the store.
    (Useful if you ever replace the session dict.)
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


def update_grid(user_id, new_grid):
    """
    Updates the user's grid snapshot.
    """
    session = get_session(user_id)
    session["grid"] = new_grid
    save_session(user_id, session)


def add_revealed_clue(user_id, clue_number):
    """
    Adds a clue to the list of revealed clues.
    """
    session = get_session(user_id)
    if clue_number not in session["revealed_clues"]:
        session["revealed_clues"].append(clue_number)
    save_session(user_id, session)
