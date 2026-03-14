sessions = {}

def get_session(user_id):

    if user_id not in sessions:
        sessions[user_id] = []

    return sessions[user_id]


def add_message(user_id, role, text):

    sessions[user_id].append({
        "role": role,
        "content": text
    })