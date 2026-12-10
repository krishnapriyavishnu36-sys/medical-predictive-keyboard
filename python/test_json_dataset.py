from preprocess import preprocess_text

sentences = preprocess_text()

print("Total sentences:", len(sentences))
print("\nFirst 5 processed sentences:")

for sentence in sentences[:5]:
    print(sentence)