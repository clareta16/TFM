# -----------------------------------------
# PERSONALITY TRAIT MAP
# YES = left word, NO = right word
# -----------------------------------------

# Human-readable explanation (NOT code)
DATA = """
YES = left word
NO  = right word
"""

# Actual Python dictionary (this is what the code uses)
TRAIT_MAP = {
    1: ("moody", "stable"),
    2: ("talkative", "quiet"),
    3: ("worried-about-debt", "calm-about-debt"),
    4: ("lively", "subdued"),
    5: ("greedy", "modest"),
    6: ("risk-taking", "cautious"),
    7: ("blaming-others", "self-responsible"),
    8: ("rule-breaking", "rule-following"),
    9: ("fed-up", "content"),
    10: ("takes-things", "honest"),
    11: ("nervous", "calm"),
    12: ("anti-marriage", "traditional"),
    13: ("party-energizer", "reserved"),
    14: ("worrier", "calm-minded"),
    15: ("background", "outgoing"),
    16: ("worried-about-mistakes", "not-bothered-by-mistakes"),
    17: ("cheater", "fair"),
    18: ("nervous", "calm"),
    19: ("takes-advantage", "fair"),
    20: ("social", "quiet"),
    21: ("lonely", "not-lonely"),
    22: ("rule-breaking", "rule-following"),
    23: ("very-lively", "not-lively"),
    24: ("hypocritical", "practices-what-they-preach")
}


# -----------------------------------------
# TRAIT BUILDERS
# -----------------------------------------

def build_aligned_traits(answers: dict[int, str]) -> list[str]:
    traits = []
    for q, ans in answers.items():
        yes_trait, no_trait = TRAIT_MAP[q]
        traits.append(yes_trait if ans == "Yes" else no_trait)
    return traits


def build_inverted_traits(answers: dict[int, str]) -> list[str]:
    traits = []
    for q, ans in answers.items():
        yes_trait, no_trait = TRAIT_MAP[q]
        traits.append(no_trait if ans == "Yes" else yes_trait)
    return traits


# -----------------------------------------
# PERSONALITY MODES
# -----------------------------------------

DEFAULT = """
Follow the PUZZLE_PROMPT.
"""

ALIGNED = f"""
You must impersonate an individual based on the personality described in the questionnaire.
Your tone, talkativeness, emotional expression, and decision-making must reflect the traits
derived from the user's answers.

DATA:
{DATA}
"""

INVERTED = f"""
You must impersonate an individual whose personality is the OPPOSITE of the user's questionnaire.
For every questionnaire item, treat "Yes" as "No" and "No" as "Yes".

DATA:
{DATA}
"""



