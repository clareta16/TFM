import os
import json
import pandas as pd

rows = []
log_dir = "../logs"

for filename in os.listdir(log_dir):

    # Skip non-JSON files
    if not filename.endswith(".json"):
        continue

    filepath = os.path.join(log_dir, filename)

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))

df = pd.DataFrame(rows)

print(df.groupby("condition").size())
