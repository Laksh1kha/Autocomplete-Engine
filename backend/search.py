def linear_search(words, prefix):
    """
    Baseline: examine dataset entries one by one.
    Returns matching words and the number of entries checked.
    """
    prefix = prefix.strip().lower()
    matches = []
    words_checked = 0
    character_comparisons = 0

    for item in words:
        words_checked += 1
        word = item["word"]
        matches_prefix = True
        if len(word) < len(prefix):
            character_comparisons += len(word)
            matches_prefix = False
        else:
            for index, char in enumerate(prefix):
                character_comparisons += 1
                if word[index] != char:
                    matches_prefix = False
                    break
        if matches_prefix:
            matches.append({
                "word": word,
                "popularity": int(item["popularity"])
            })

    matches.sort(key=lambda item: (-item["popularity"], item["word"]))
    return matches, {
        "words_checked": words_checked,
        "character_comparisons": character_comparisons
    }
