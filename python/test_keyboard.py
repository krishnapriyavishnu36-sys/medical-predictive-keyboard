
import streamlit as st
import streamlit.components.v1 as components
import json
import re
from pathlib import Path

# Import our capitalization function
from capitalization import capitalize_text


# ----------------------------------
# 1. Locate project files
# ----------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

COMPONENT_DIR = PROJECT_DIR / "python" / "keyboard_component"
MODEL_PATH = PROJECT_DIR / "models" / "ngram_model.json"


# ----------------------------------
# 2. Register keyboard component
# ----------------------------------

keyboard_input = components.declare_component(
    "ngram_keyboard",
    path=str(COMPONENT_DIR)
)


# ----------------------------------
# 3. Load N-gram model
# ----------------------------------

with open(MODEL_PATH, "r", encoding="utf-8") as file:
    model = json.load(file)


# ----------------------------------
# 4. Generate suggestions
# ----------------------------------

def predict_suggestions(text):

    words = re.findall(
        r"[a-z]+(?:'[a-z]+)?|[0-9]+",
        text.lower()
    )

    if not words:
        return []

    predictions = []

    # Try trigram predictions first
    if len(words) >= 2:

        previous_word = words[-2]
        current_word = words[-1]

        for item in model["trigram"]:

            if (
                item["word1"] == previous_word
                and item["word2"] == current_word
            ):
                predictions.append({
                    "word": item["next_word"],
                    "probability": item["probability"],
                    "mode": "next"
                })

    # If no trigram predictions, try bigram
    if not predictions:

        current_word = words[-1]

        for item in model["bigram"]:

            if item["previous_word"] == current_word:

                predictions.append({
                    "word": item["next_word"],
                    "probability": item["probability"],
                    "mode": "next"
                })

    # If next-word predictions are unavailable,
    # search for words matching the typed prefix
    if not predictions:

        current_word = words[-1]

        for item in model["unigram"]:

            candidate = item["word"]

            if (
                candidate.startswith(current_word)
                and candidate != current_word
            ):
                predictions.append({
                    "word": candidate,
                    "probability": item["probability"],
                    "mode": "completion"
                })

    # Sort and remove duplicate suggestions
    predictions.sort(
        key=lambda item: item["probability"],
        reverse=True
    )

    unique = []
    seen = set()

    for item in predictions:

        if item["word"] not in seen:
            seen.add(item["word"])
            unique.append(item)

        if len(unique) == 3:
            break

    return unique


# ----------------------------------
# 5. Minimal Streamlit page
# ----------------------------------

st.set_page_config(
    page_title="N-Gram Predictive Keyboard",
    layout="centered"
)

# Keep input text between Streamlit reruns
if "keyboard_text" not in st.session_state:
    st.session_state.keyboard_text = ""

if "last_event_id" not in st.session_state:
    st.session_state.last_event_id = None


# Generate suggestions from current text
suggestions = predict_suggestions(
    st.session_state.keyboard_text
)


# Display only the input and suggestion bar
result = keyboard_input(
    text=st.session_state.keyboard_text,
    suggestions=suggestions,
    key="keyboard"
)


# ----------------------------------
# 6. Receive changes from JavaScript
# ----------------------------------

if result is not None:

    event_id = result.get("event_id")

    if event_id != st.session_state.last_event_id:

        st.session_state.last_event_id = event_id

        # Get text entered by the user
        entered_text = result.get("text", "")

        # Apply automatic capitalization
        corrected_text = capitalize_text(entered_text)

        # Store corrected text
        st.session_state.keyboard_text = corrected_text

        # Refresh the keyboard
        st.rerun()
