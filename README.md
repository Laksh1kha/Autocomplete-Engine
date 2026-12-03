# Autocomplete Engine

A full-stack autocomplete demo using a Python Trie, Flask API, and HTML/CSS/JavaScript frontend.

## Features

- Loads a JSON dataset containing 310,806 dictionary words and popularity scores.
- Inserts words into a Trie and searches by prefix.
- Returns every matching word, sorted by popularity (descending), then alphabetically for ties.
- Runs a separate linear-search baseline and reports structural operation counts.
- Handles missing/empty prefixes, invalid characters, long prefixes, and no-match searches.
- Includes automated Trie and API tests.

## Technology

- Frontend: HTML, CSS, JavaScript
- Backend: Python + Flask
- Data structure: Trie (prefix tree)
- Dataset: JSON
- Version control: Git

## Dataset note — important for the viva

The word list is based on the locally available CMU Pronouncing Dictionary. The popularity scores are **synthetic illustrative demo weights**, not measured search frequency or real user analytics. The dataset metadata states this explicitly. Do not describe these scores as real-world popularity statistics.

## Run on Windows

1. Install Python 3.10 or newer.
2. Extract this project ZIP.
3. Open the extracted `Autocomplete-Engine` folder in VS Code.
4. Open Terminal → New Terminal.
5. Run:

   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   python -m pip install -r requirements.txt
   python -m backend.app
   ```

6. Open `http://127.0.0.1:5000` in your browser.

You can also double-click `run.bat` to install Flask and start the server.

## Run tests

From the project root, with the virtual environment activated:

```powershell
python -m unittest discover -s tests -v
```

## API endpoints

- `GET /api/health` — server health and dataset size.
- `GET /api/stats` — dataset metadata.
- `GET /api/search?prefix=app` — ranked suggestions and algorithm metrics.

## How the comparison works

- Linear Search checks dataset words one by one and counts word entries checked and character comparisons.
- Trie search follows the prefix path and traverses the matching subtree to collect all matches; it counts Trie nodes visited.
- The UI also reports how many nonmatching word entries were not individually checked as words by the Trie.
- These are structural counts, **not a wall-clock speed benchmark**. A Trie still has to traverse the matching subtree when the requirement is to return every matching word. Do not claim that the displayed values prove a specific runtime speedup.

## Complexity

Let `N` be the number of words, `P` the prefix length, `K` the number of matching words, and `S` the number of Trie nodes explored in the matching subtree.

- Trie insertion for a word of length `L`: `O(L)` time.
- Prefix navigation: `O(P)` time.
- Collecting all matches: `O(S)` time.
- Sorting `K` suggestions: `O(K log K)` time.
- Linear baseline: up to `O(N * P)` character comparisons.
- Trie space: proportional to the number of distinct character-prefix nodes, bounded by total characters in the dataset.

## Project structure

```text
Autocomplete-Engine/
├── backend/
│   ├── app.py
│   ├── trie.py
│   ├── search.py
│   └── data.json
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── tests/
│   ├── test_trie.py
│   └── test_api.py
├── requirements.txt
├── run.bat
├── .gitignore
└── README.md
```

## Known scope

This is a local demonstration app. It does not include accounts, a database, deployment, or live learning from user searches. Those are outside the core problem statement.
