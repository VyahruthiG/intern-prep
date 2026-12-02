import os

FILE_NAME = os.path.join(os.path.dirname(__file__), "sample.txt")


def get_count(item):
    return item[1]


if not os.path.exists(FILE_NAME):
    print("sample.txt not found. Create it in the same folder as this script.")
else:
    with open(FILE_NAME, "r", encoding="utf-8") as file:
        text = file.read()

    counts = {}
    total_words = 0

    for word in text.lower().split():
        word = word.strip(".,!?;:\"'()-")
        if word == "":
            continue
        counts[word] = counts.get(word, 0) + 1
        total_words = total_words + 1

    sorted_words = sorted(counts.items(), key=get_count, reverse=True)

    print(f"Total words: {total_words}")
    print(f"Unique words: {len(counts)}")
    print("\nTop 10 words:")
    print(f"{'Word':<15}{'Count':>5}")
    for word, count in sorted_words[:10]:
        print(f"{word:<15}{count:>5}")