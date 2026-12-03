class TrieNode:
    """One character position in the Trie."""
    __slots__ = ("children", "is_end", "word", "popularity")

    def __init__(self):
        self.children = {}
        self.is_end = False
        self.word = None
        self.popularity = 0


class Trie:
    """Prefix tree supporting insertion and prefix lookup."""

    def __init__(self):
        self.root = TrieNode()
        self.word_count = 0

    def insert(self, word, popularity=0):
        word = word.strip().lower()
        if not word:
            raise ValueError("Word cannot be empty.")
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]

        if not node.is_end:
            self.word_count += 1
        node.is_end = True
        node.word = word
        node.popularity = int(popularity)

    def search_prefix(self, prefix):
        """
        Return every word under prefix.
        node_visits counts the prefix path plus nodes explored below it.
        """
        prefix = prefix.strip().lower()
        if not prefix:
            raise ValueError("Prefix cannot be empty.")

        node = self.root
        node_visits = 0

        # Follow the prefix path.
        for char in prefix:
            node_visits += 1
            if char not in node.children:
                return [], node_visits
            node = node.children[char]

        matches = []

        def collect(current):
            nonlocal node_visits
            node_visits += 1
            if current.is_end:
                matches.append({
                    "word": current.word,
                    "popularity": current.popularity
                })
            for child in current.children.values():
                collect(child)

        collect(node)
        matches.sort(key=lambda item: (-item["popularity"], item["word"]))
        return matches, node_visits
