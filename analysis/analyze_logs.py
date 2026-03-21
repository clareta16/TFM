import os
import json
import pandas as pd

rows = []
log_dir = "../logs"

for filename in os.listdir(log_dir):
    if not filename.endswith(".json"):
        continue

    filepath = os.path.join(log_dir, filename)

    with open(filepath, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except:
            continue

        for entry in data:
            if "speaker" in entry:
                rows.append(entry)

df = pd.DataFrame(rows)

summary = df.groupby("condition").size().reset_index(name="count")
print(summary)

