import json
import os
import pandas as pd

rows = []

for file in os.listdir("../logs"):

    with open(f"../logs/{file}") as f:

        for line in f:
            rows.append(json.loads(line))

df = pd.DataFrame(rows)

print(df.groupby("condition").size())