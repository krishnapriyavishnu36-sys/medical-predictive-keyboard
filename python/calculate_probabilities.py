
from collections import Counter, defaultdict

from preprocess import preprocess_text


# Step 1: Load the training sentences
sentences = preprocess_text()

# Step 1: Calculate unigram counts

unigram_counts = Counter()

for sentence in sentences:
    for word in sentence:
        unigram_counts[word] += 1


# Step 2: Calculate total number of words

total_words = sum(unigram_counts.values())


# Step 3: Calculate unigram probabilities

unigram_probabilities = {}

for word, count in unigram_counts.items():
    probability = count / total_words
    unigram_probabilities[word] = probability
# Step 2: Create counters
bigram_counts = Counter()
trigram_counts = Counter()

# These will store the total occurrences of each context
bigram_context_counts = Counter()
trigram_context_counts = Counter()


# Step 3: Count bigrams and their contexts
for sentence in sentences:

    for i in range(len(sentence) - 1):

        bigram = (sentence[i], sentence[i + 1])

        bigram_counts[bigram] += 1

        bigram_context_counts[sentence[i]] += 1


# Step 4: Count trigrams and their contexts
for sentence in sentences:

    for i in range(len(sentence) - 2):

        trigram = (
            sentence[i],
            sentence[i + 1],
            sentence[i + 2]
        )

        trigram_counts[trigram] += 1

        context = (sentence[i], sentence[i + 1])

        trigram_context_counts[context] += 1


# Step 5: Calculate bigram probabilities
bigram_probabilities = {}

for bigram, count in bigram_counts.items():

    previous_word = bigram[0]

    probability = count / bigram_context_counts[previous_word]

    bigram_probabilities[bigram] = probability


# Step 6: Calculate trigram probabilities
trigram_probabilities = {}

for trigram, count in trigram_counts.items():

    context = (trigram[0], trigram[1])

    probability = count / trigram_context_counts[context]

    trigram_probabilities[trigram] = probability


# Step 7: Display selected probabilities
print("\nBIGRAM PROBABILITIES")

for bigram, probability in bigram_probabilities.items():

    if bigram[0] == "to":
        print(bigram, ":", round(probability * 100, 2), "%")


print("\nTRIGRAM PROBABILITIES")

for trigram, probability in trigram_probabilities.items():

    if trigram[:2] == ("am", "learning"):
        print(trigram, ":", round(probability * 100, 2), "%")


# Step 8: Create the next-word prediction function

def predict_next_word(input_text):

    # Convert input into lowercase words
    words = input_text.lower().split()

    # If the user enters two or more words,
    # try the trigram model first
    if len(words) >= 2:

        context = (words[-2], words[-1])

        predictions = {}

        for trigram, probability in trigram_probabilities.items():

            if trigram[:2] == context:

                next_word = trigram[2]

                predictions[next_word] = probability

        if predictions:
            return sorted(
                predictions.items(),
                key=lambda item: item[1],
                reverse=True
            )

    # If trigram prediction is unavailable,
    # try the bigram model
    if len(words) >= 1:

        previous_word = words[-1]

        predictions = {}

        for bigram, probability in bigram_probabilities.items():

            if bigram[0] == previous_word:

                next_word = bigram[1]

                predictions[next_word] = probability

        if predictions:
            return sorted(
                predictions.items(),
                key=lambda item: item[1],
                reverse=True
            )

    return []


# Step 9: Test predictions

test_inputs = [
    "i am",
    "am going",
    "i want",
    "python is",
    "natural language"
]

for text in test_inputs:

    predictions = predict_next_word(text)

    print("\nInput:", text)

    if predictions:
        print("Predictions:")

        for word, probability in predictions:
            print(word, ":", round(probability * 100, 2), "%")

    else:
        print("No prediction found.")