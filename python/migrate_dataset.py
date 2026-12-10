
import json
from pathlib import Path

# Find the main project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Existing and new dataset paths
OLD_DATASET = PROJECT_DIR / "dataset" / "training_corpus.txt"
NEW_DATASET = PROJECT_DIR / "dataset" / "training_data.json"

# Read all existing sentences
with open(OLD_DATASET, "r", encoding="utf-8") as file:
    sentences = [
        line.strip()
        for line in file
        if line.strip()
    ]

# Prepare JSON data
data = {
    "texts": sentences
}

# Save sentences into JSON
with open(NEW_DATASET, "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4, ensure_ascii=False)

print("Dataset migration completed!")
print("Total sentences:", len(sentences))
print("Saved to:", NEW_DATASET)