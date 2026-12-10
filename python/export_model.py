
import json
from pathlib import Path

from calculate_probabilities import (
    unigram_probabilities,
    bigram_probabilities,
    trigram_probabilities
)

# Step 1: Find the project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Step 2: Define the JSON output path
MODEL_PATH = PROJECT_DIR / "models" / "ngram_model.json"

# Step 3: Prepare the model data
model_data = {

    "unigram": [
        {
            "word": word,
            "probability": probability
        }
        for word, probability in unigram_probabilities.items()
    ],

    "bigram": [
        {
            "previous_word": bigram[0],
            "next_word": bigram[1],
            "probability": probability
        }
        for bigram, probability in bigram_probabilities.items()
    ],

    "trigram": [
        {
            "word1": trigram[0],
            "word2": trigram[1],
            "next_word": trigram[2],
            "probability": probability
        }
        for trigram, probability in trigram_probabilities.items()
    ]
}

# Step 4: Save the model as a JSON file
with open(MODEL_PATH, "w", encoding="utf-8") as file:
    json.dump(model_data, file, indent=4)

# Step 5: Confirm successful export
print("Model exported successfully!")

print("Saved location:", MODEL_PATH)

print("Total unigrams:", len(model_data["unigram"]))
print("Total bigrams:", len(model_data["bigram"]))
print("Total trigrams:", len(model_data["trigram"]))
