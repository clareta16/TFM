# session_manager.py
sessions = {}

def get_session(user_id):
    if user_id not in sessions:
        sessions[user_id] = {
            "messages": [],
            "revealed_clues": set()  # track which clues have been shared
        }
    return sessions[user_id]

def add_message(user_id, role, text):
    session = get_session(user_id)
    session["messages"].append({"role": role, "content": text})

def mark_clue_revealed(user_id, clue_number):
    session = get_session(user_id)
    session["revealed_clues"].add(clue_number)