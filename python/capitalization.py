
import spacy
import json
import re
from pathlib import Path


# ----------------------------------
# 1. Load English language model
# ----------------------------------

nlp = spacy.load("en_core_web_sm")


# ----------------------------------
# 2. Locate training dataset
# ----------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_DIR / "dataset" / "training_data.json"


# ----------------------------------
# 3. Load saved proper names
# ----------------------------------

def load_proper_names():

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    names = data.get("proper_names", [])

    name_parts = {}

    for name in names:
        for part in re.findall(r"[a-zA-Z]+", name):
            name_parts[part.lower()] = part.capitalize()

    return names, name_parts


# ----------------------------------
# 4. English capitalization rules
# ----------------------------------

DAYS = {
    "monday", "tuesday", "wednesday", "thursday",
    "friday", "saturday", "sunday"
}

MONTHS = {
    "january", "february", "march", "april",
    "may", "june", "july", "august",
    "september", "october", "november", "december"
}

LANGUAGES_AND_NATIONALITIES = {
    "english", "hindi", "malayalam", "tamil",
    "telugu", "french", "german", "spanish",
    "indian", "american", "british", "chinese",
    "japanese", "canadian", "australian"
}

# Words that should normally remain lowercase
COMMON_WORDS = {
    "is", "am", "are", "was", "were",
    "be", "been", "being", "the", "a", "an",
    "and", "or", "but", "of", "in", "on",
    "at", "to", "for", "from", "with",
    "my", "your", "his", "her", "our",
    "their", "it", "this", "that",
    "do", "does", "did", "have", "has",
    "had", "can", "could", "will", "would",
    "should", "shall", "may", "might",
    "must", "not", "no", "yes", "as",
    "if", "then", "than", "so", "what",
    "when", "where", "who", "why", "how"
}


# ----------------------------------
# 5. Main capitalization function
# ----------------------------------

def capitalize_text(text):

    if not text:
        return text

    # Load custom names
    proper_names, name_parts = load_proper_names()

    # ----------------------------------
    # Match complete saved names
    # ----------------------------------

    for name in sorted(proper_names, key=len, reverse=True):

        pattern = (
            r"(?<!\w)" +
            re.escape(name) +
            r"(?!\w)"
        )

        text = re.sub(
            pattern,
            lambda match: name,
            text,
            flags=re.IGNORECASE
        )

    # ----------------------------------
    # Analyze user input using spaCy
    # ----------------------------------

    doc = nlp(text)

    entity_words = set()

    for ent in doc.ents:

        if ent.label_ in {
            "PERSON", "ORG", "GPE", "LOC",
            "FAC", "PRODUCT", "EVENT", "WORK_OF_ART"
        }:

            for token in ent:

                if token.lower_ not in COMMON_WORDS:
                    entity_words.add(token.i)

    # ----------------------------------
    # Apply capitalization rules
    # ----------------------------------

    corrected_text = ""

    for token in doc:

        word = token.text
        lower_word = word.lower()

        # Rule 1: Always capitalize pronoun I
        if lower_word == "i":
            word = "I"

        # Rule 2: Saved proper-name components
        elif lower_word in name_parts:
            word = name_parts[lower_word]

        # Rule 3: Common words stay lowercase
        elif lower_word in COMMON_WORDS:
            word = lower_word

        # Rule 4: Recognized named entities
        elif token.i in entity_words:
            word = word.capitalize()

        # Rule 5: Days and months
        elif lower_word in DAYS or lower_word in MONTHS:
            word = word.capitalize()

        # Rule 6: Languages and nationalities
        elif lower_word in LANGUAGES_AND_NATIONALITIES:
            word = word.capitalize()

        # Preserve original spaces and punctuation
        if token.whitespace_:
            corrected_text += word + token.whitespace_
        else:
            corrected_text += word

    # ----------------------------------
    # Rule 7: Capitalize sentence beginnings
    # ----------------------------------

    corrected_text = re.sub(
        r"(^|[.!?]\s+)([a-z])",
        lambda match: (
            match.group(1) + match.group(2).upper()
        ),
        corrected_text
    )

    return corrected_text
