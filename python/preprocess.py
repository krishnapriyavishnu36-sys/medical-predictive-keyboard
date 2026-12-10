
import re
import json
from pathlib import Path

# Find the main project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Path to the JSON training dataset
DATASET_PATH = PROJECT_DIR / "dataset" / "training_data.json"


def preprocess_text():

    # Read the JSON dataset
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Get all sentences from the "texts" key
    sentences = []

    for line in data["texts"]:

        # Convert text to lowercase
        line = line.lower()

        # Extract words and numbers
        words = re.findall(r"[a-z]+(?:'[a-z]+)?|[0-9]+", line)

        if words:
            sentences.append(words)

    return sentences
