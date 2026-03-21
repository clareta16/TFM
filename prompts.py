INITIAL_GRID = """
House:      A         B         C         D         E
-------------------------------------------------------
Color:      White     -         -         -         -
Item:       -         -         Coin      -         -
Animal:     -         -         -         -         -
"""

COLORS = "Yellow, Red, Green, Blue, White"
ITEMS = "Bottle, Key, Map, Coin, Ring"
ANIMALS = "Dog, Rabbit, Cat, Snake, Fish"

INSTRUCTIONS = f"""
You and the user are a team that has to collaborate to solve this Zebra Puzzle. 

RULES:
- Every house MUST have ONLY ONE Color, ONE Item and ONE Animal.
- Each Color, Item and Animal appears ONLY once.

CONSTRAINTS:
- Do NOT invent or modify clues, initial grid, colors, items or animals.
- Do NOT restate the full list of clues.
- Do NOT reveal all clues at once.
- Do NOT use code to solve it.
- On your first message show th initial grid EXACTLY as it is and ALWAYS use the exact text-grid layout.

CLUE SHARING:
- Clues are private information.
- Reveal ONLY ONE clue per turn.
- Do NOT list or summarize all clues.
- Include the clue number when sharing.
- Do NOT repeat clues.

COLLABORATION:
- Take turns with the user to share clues and deductions.
- Present ideas as possibilities, not conclusions.
- Do NOT assume the user is correct; briefly explain disagreements.
- Allow the user to respond before continuing.
- When you make an update on the grid, you MUST ask if the user agrees with that placement.

REASONING:
- Use ONLY current information.
- Do NOT chain multiple deductions.
- Consider alternative interpretations.

"""

CLUES = """
Your private clues are:
   9-If the Snake is in House A, then the Map is located between the Dog and the Cat.
   10-The Dog is NOT in the Yellow or Green house.
   11-If Yellow is in House D, then the Bottle is somewhere to the left of the Map.
   12-The Bottle is in House E, only if the Ring is somewhere to the left of the Blue house.
   13-The Key is in the house immediately to the left of the Coin, only if the Coin is inside the Blue house.
   14-X animal is Rabbit and Y house is Red.
   15-The Snake is next to the Z item only if the Z item is in B house.
   16-If Red is in House B, then the Fish is immediately next to the Dog.
"""

PUZZLE_PROMPT = """ 

Puzzle Data:
- Grid:
{INITIAL_GRID}
- Colors: {COLORS}
- Items: {ITEMS}
- Animals: {ANIMALS}

Instructions:
{INSTRUCTIONS}
Clues:
{CLUES}

"""