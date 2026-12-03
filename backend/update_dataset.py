
import json
import urllib.request
import re
import shutil
from pathlib import Path
from datetime import datetime, timezone

DATA_FILE = Path(__file__).parent / "data.json"

URL = "https://raw.githubusercontent.com/jeremy-rifkin/Wordlist/master/master.txt"

print("Downloading English wordlist...")

request = urllib.request.Request(
    URL,
    headers={"User-Agent": "Autocomplete-Engine"}
)

with urllib.request.urlopen(request, timeout=60) as response:
    downloaded = response.read().decode("utf-8")

print("Loading existing dataset...")

with open(DATA_FILE, "r", encoding="utf-8") as file:
    dataset = json.load(file)

existing = {
    item["word"]: item["popularity"]
    for item in dataset["words"]
}

new_words = set()

for line in downloaded.splitlines():
    word = line.strip().lower()

    if re.fullmatch(r"[a-z]+", word):
        new_words.add(word)

merged = dict(existing)

for word in new_words:
    if word not in merged:
        merged[word] = 10

print("Creating backup...")

backup = DATA_FILE.with_name("data_backup.json")
shutil.copy2(DATA_FILE, backup)

words = [
    {"word": word, "popularity": popularity}
    for word, popularity in sorted(merged.items())
]

dataset["words"] = words
dataset["metadata"]["word_count"] = len(words)
dataset["metadata"]["name"] = "Expanded English word dataset"
dataset["metadata"]["word_source"] = (
    "CMU Pronouncing Dictionary and jeremy-rifkin/Wordlist"
)
dataset["metadata"]["popularity_note"] = (
    "Original scores preserved; newly added words have "
    "synthetic demo scores of 10, not measured search frequencies."
)

with open(DATA_FILE, "w", encoding="utf-8") as file:
    json.dump(dataset, file, ensure_ascii=False)

print("\nDataset updated successfully!")
print("Total unique words:", len(words))
print("New words added:", len(new_words - set(existing)))
print("Backup:", backup)
