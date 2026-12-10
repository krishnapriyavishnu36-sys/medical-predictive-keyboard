
import difflib

from preprocess import preprocess_text


# Step 1: Load the training sentences
sentences = preprocess_text()


# Step 2: Create a vocabulary from the training data
vocabulary = set()

for sentence in sentences:
    for word in sentence:
        vocabulary.add(word)


# Step 3: Define the spelling correction function
def correct_word(word):

    # If the word already exists, keep it unchanged
    if word in vocabulary:
        return word

    # Find the closest matching word
    matches = difflib.get_close_matches(
        word,
        vocabulary,
        n=1,
        cutoff=0.75
    )

    # Return the corrected word if a match exists
    if matches:
        return matches[0]

    # Otherwise, keep the original word
    return word


# Step 4: Correct an entire input sentence
def correct_text(input_text):

    words = input_text.lower().split()

    corrected_words = []

    for word in words:
        corrected_word = correct_word(word)
        corrected_words.append(corrected_word)

    return " ".join(corrected_words)


# Step 5: Test spelling correction
if __name__ == "__main__":

    test_inputs = [
        "natural lanuguage",
        "pyhton programming",
        "machien learning",
        "krishna",
        "ok"
    ]

    for text in test_inputs:

        corrected_text = correct_text(text)

        print("\nOriginal input:", text)
        print("Corrected input:", corrected_text)
