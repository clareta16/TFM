COOP_WORDS = ["we","let's","together"]
REASON_WORDS = ["if","then","because","maybe"]

def cooperation_score(text):
    return sum(word in text.lower() for word in COOP_WORDS)

def reasoning_score(text):
    return sum(word in text.lower() for word in REASON_WORDS)