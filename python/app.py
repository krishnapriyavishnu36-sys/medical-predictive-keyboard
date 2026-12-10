
import streamlit as st
import json
import sys
import re
import subprocess
from pathlib import Path
from collections import Counter

# -----------------------------------------
# 1. Import spelling correction
# -----------------------------------------

PYTHON_DIR = Path(__file__).resolve().parent
PROJECT_DIR = PYTHON_DIR.parent

sys.path.insert(0, str(PYTHON_DIR))

from spell_corrector import correct_text, vocabulary


# -----------------------------------------
# 2. Define project file paths
# -----------------------------------------

DATASET_PATH = PROJECT_DIR / "dataset" / "training_corpus.txt"

MODEL_PATH = PROJECT_DIR / "models" / "ngram_model.json"

EXPORT_SCRIPT = PYTHON_DIR / "export_model.py"


# -----------------------------------------
# 3. Configure Streamlit
# -----------------------------------------

st.set_page_config(
    page_title="N-Gram Predictive Keyboard",
    page_icon="⌨️",
    layout="centered"
)


# -----------------------------------------
# 4. Tokenize text
# -----------------------------------------

def tokenize(text):

    return re.findall(
        r"[a-z]+(?:'[a-z]+)?|[0-9]+",
        text.lower()
    )


# -----------------------------------------
# 5. Load the trained model
# -----------------------------------------

def load_model():

    with open(MODEL_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


model = load_model()


# -----------------------------------------
# 6. Save new text to original dataset
# -----------------------------------------

def save_to_dataset(text):

    text = text.strip()

    if not text:
        return False, "Please enter some text."

    if not DATASET_PATH.exists():
        return False, "Training dataset was not found."

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        existing_lines = file.readlines()

    # Avoid saving the exact same sentence twice.
    if any(line.strip().casefold() == text.casefold()
           for line in existing_lines):

        return False, "This exact text is already in your dataset."

    # Append directly to the original training dataset.
    with open(DATASET_PATH, "a", encoding="utf-8") as file:
        file.write("\n" + text)

    # Immediately learn the new words for spelling correction.
    vocabulary.update(tokenize(text))

    # Retrain and export the N-gram model.
    result = subprocess.run(
        [sys.executable, str(EXPORT_SCRIPT)],
        cwd=str(PYTHON_DIR),
        capture_output=True,
        text=True
    )

    if result.returncode != 0:

        return False, (
            "Text was saved, but model retraining failed:\n"
            + result.stderr
        )

    return True, "New text saved and N-gram model retrained!"


# -----------------------------------------
# 7. Find next-word predictions
# -----------------------------------------

def predict_next_word(input_text):

    words = tokenize(input_text)

    if not words:
        return []

    predictions = []

    # Try trigram first.
    if len(words) >= 2:

        word1 = words[-2]
        word2 = words[-1]

        for item in model["trigram"]:

            if (item["word1"] == word1 and
                    item["word2"] == word2):

                predictions.append(
                    (item["next_word"], item["probability"])
                )

    # Try bigram if trigram is unavailable.
    if not predictions:

        previous_word = words[-1]

        for item in model["bigram"]:

            if item["previous_word"] == previous_word:

                predictions.append(
                    (item["next_word"], item["probability"])
                )

    # Try unigram if no context prediction exists.
    if not predictions:

        for item in model["unigram"]:

            predictions.append(
                (item["word"], item["probability"])
            )

    # Include predictions learned from the original dataset.
    # The updated JSON model already includes newly saved text.

    predictions.sort(
        key=lambda item: item[1],
        reverse=True
    )

    return predictions[:3]


# -----------------------------------------
# 8. Find autocomplete suggestions
# -----------------------------------------

def autocomplete(partial_word):

    if not partial_word:
        return []

    matches = [
        word for word in vocabulary
        if word.startswith(partial_word)
        and word != partial_word
    ]

    return sorted(matches)[:3]


# -----------------------------------------
# 9. Add a completed word to the input
# -----------------------------------------

def select_completion(word):

    current_text = st.session_state.get("user_text", "")

    parts = current_text.rsplit(None, 1)

    if parts:
        if len(parts) == 2:
            current_text = parts[0] + " "
        else:
            current_text = ""

    st.session_state["user_text"] = current_text + word + " "


# -----------------------------------------
# 10. Add a predicted next word
# -----------------------------------------

def select_next_word(word):

    current_text = st.session_state.get("user_text", "")

    if current_text and not current_text[-1].isspace():
        current_text += " "

    st.session_state["user_text"] = current_text + word + " "


# -----------------------------------------
# 11. Application heading
# -----------------------------------------

st.title("⌨️ N-Gram Predictive Keyboard")

st.write(
    "Type anything. Get spelling corrections, "
    "word completions and next-word predictions."
)


# -----------------------------------------
# 12. Display save messages
# -----------------------------------------

if "save_message" in st.session_state:

    message = st.session_state.pop("save_message")

    st.success(message)


# -----------------------------------------
# 13. User input
# -----------------------------------------

user_text = st.text_area(
    "Enter your text",
    placeholder="Start typing here...",
    height=120,
    key="user_text"
)


# -----------------------------------------
# 14. Learn and save button
# -----------------------------------------

if st.button(
    "📚 Learn and Save to Main Dataset",
    use_container_width=True
):

    success, message = save_to_dataset(user_text)

    if success:

        st.session_state["save_message"] = message

        # Reload the application with the new model.
        st.rerun()

    else:

        st.warning(message)


# -----------------------------------------
# 15. Show word autocomplete
# -----------------------------------------

if user_text and not user_text[-1].isspace():

    current_words = tokenize(user_text)

    if current_words:

        partial_word = current_words[-1]

        matches = autocomplete(partial_word)

        if matches:

            st.subheader("Word suggestions")

            columns = st.columns(len(matches))

            for i, word in enumerate(matches):

                columns[i].button(
                    word,
                    key=f"completion_{i}",
                    on_click=select_completion,
                    args=(word,),
                    use_container_width=True
                )


# -----------------------------------------
# 16. Spelling correction
# -----------------------------------------

if user_text.strip():

    corrected_text = correct_text(user_text)

    st.subheader("Spelling correction")

    st.success(corrected_text)


    # -------------------------------------
    # 17. Next-word predictions
    # -------------------------------------

    predictions = predict_next_word(corrected_text)

    st.subheader("Next-word suggestions")

    if predictions:

        columns = st.columns(len(predictions))

        for i, (word, probability) in enumerate(predictions):

            percentage = probability * 100

            columns[i].button(
                f"{word}\n{percentage:.2f}%",
                key=f"prediction_{i}",
                on_click=select_next_word,
                args=(word,),
                use_container_width=True
            )

    else:

        st.info("No predictions available.")


# -----------------------------------------
# 18. Dataset statistics
# -----------------------------------------

st.divider()

st.subheader("Training dataset statistics")

with open(DATASET_PATH, "r", encoding="utf-8") as file:

    corpus_text = file.read()

all_words = tokenize(corpus_text)

col1, col2 = st.columns(2)

col1.metric(
    "Total word occurrences",
    len(all_words)
)

col2.metric(
    "Unique words",
    len(set(all_words))
)