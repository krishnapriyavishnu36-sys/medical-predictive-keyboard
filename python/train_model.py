from collections import Counter
from preprocess import preprocess_text

sentences = preprocess_text()
#print("sentences: ", sentences)
all_words = []

for sentence in sentences:
    for word in sentence:
        all_words.append(word)
    #("all_words: ", all_words)

unigram_counts = Counter(all_words)
bigram_counts = Counter()
trigram_counts = Counter()

for sentence in sentences:

    for j in range(len(sentence) - 2):
        trigram = (sentence[j], sentence[j + 1], sentence[j + 2])

        trigram_counts[trigram] += 1
for sentence in sentences:

    for i in range(len(sentence) - 1):

        bigram = (sentence[i], sentence[i + 1])

        bigram_counts[bigram] += 1

#print("unidram_counter: ", unigram_counts)

print("Total sentences:", len(sentences))

print("\nTotal words:", len(all_words))

print("\nUnique words:", len(unigram_counts))

print("\nUnigram word counts:")

for word, count in unigram_counts.most_common():
    print(word, ":", count)

print("\nnBigram counts:")

for bigram, count in bigram_counts.most_common():
    print(bigram, ":", count)
print("\nnTrigram counts:")

for trigram, count in trigram_counts.most_common():
    print(trigram, ":", count)