from pathlib import Path
import json
import re

from flask import Flask, jsonify, request, send_from_directory

from backend.trie import Trie
from backend.search import linear_search

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"
DATA_PATH = Path(__file__).resolve().parent / "data.json"

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")

def load_dataset():
    with DATA_PATH.open("r", encoding="utf-8") as file:
        payload = json.load(file)
    records = payload.get("words", [])
    cleaned = []
    seen = {}
    for item in records:
        word = str(item.get("word", "")).strip().lower()
        if not re.fullmatch(r"[a-z]{1,50}", word):
            continue
        try:
            score = int(item.get("popularity", 0))
        except (TypeError, ValueError):
            score = 0
        score = max(0, min(score, 100))
        if word not in seen or score > seen[word]:
            seen[word] = score
    cleaned = [{"word": word, "popularity": score} for word, score in seen.items()]
    return payload.get("metadata", {}), sorted(cleaned, key=lambda x: x["word"])

DATA_METADATA, WORDS = load_dataset()
TRIE = Trie()
for record in WORDS:
    TRIE.insert(record["word"], record["popularity"])


@app.get("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "dataset_words": len(WORDS)})


@app.get("/api/stats")
def stats():
    return jsonify({
        "word_count": len(WORDS),
        "dataset_name": DATA_METADATA.get("name", "Word dataset"),
        "word_source": DATA_METADATA.get("word_source", "Unknown"),
        "popularity_note": DATA_METADATA.get(
            "popularity_note", "Popularity scores are supplied with the dataset."
        )
    })


@app.get("/api/search")
def search():
    raw_prefix = request.args.get("prefix")
    if raw_prefix is None:
        return jsonify({"error": "Please provide a prefix query parameter."}), 400

    prefix = raw_prefix.strip().lower()
    if not prefix:
        return jsonify({"error": "Please type at least one letter."}), 400
    if len(prefix) > 50:
        return jsonify({"error": "Prefix must be 50 characters or fewer."}), 400
    if not re.fullmatch(r"[a-z]+", prefix):
        return jsonify({"error": "Use English letters A-Z only."}), 400

    trie_matches, trie_node_visits = TRIE.search_prefix(prefix)
    linear_matches, linear_stats = linear_search(WORDS, prefix)

    # A correctness guard: both independent implementations should agree.
    trie_pairs = [(x["word"], x["popularity"]) for x in trie_matches]
    linear_pairs = [(x["word"], x["popularity"]) for x in linear_matches]
    if trie_pairs != linear_pairs:
        app.logger.error("Trie and linear-search results do not match for prefix %r", prefix)
        return jsonify({"error": "Internal search consistency check failed."}), 500

    matching_count = len(trie_matches)
    avoided_entries = max(0, len(WORDS) - matching_count)

    return jsonify({
        "prefix": prefix,
        "suggestions": trie_matches,
        "total_matches": matching_count,
        "metrics": {
            "dataset_words": len(WORDS),
            "linear_words_checked": linear_stats["words_checked"],
            "linear_character_comparisons": linear_stats["character_comparisons"],
            "trie_nodes_visited": trie_node_visits,
            "nonmatching_word_entries_not_individually_checked": avoided_entries,
            "note": (
                "These are structural operation counts, not a wall-clock speed benchmark. "
                "Trie node visits and linear word/character checks are different operation types. "
                "The Trie still traverses the matching prefix subtree to collect every result."
            )
        }
    })


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "API endpoint not found."}), 404
    return "Page not found", 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
