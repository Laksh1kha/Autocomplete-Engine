import unittest
from backend.trie import Trie
from backend.search import linear_search


class TrieTests(unittest.TestCase):
    def setUp(self):
        self.trie = Trie()
        self.records = [
            {"word": "apple", "popularity": 95},
            {"word": "application", "popularity": 88},
            {"word": "apply", "popularity": 82},
            {"word": "banana", "popularity": 90},
        ]
        for item in self.records:
            self.trie.insert(item["word"], item["popularity"])

    def test_prefix_returns_only_matching_words(self):
        results, _ = self.trie.search_prefix("app")
        self.assertEqual([x["word"] for x in results], ["apple", "application", "apply"])

    def test_results_sorted_by_popularity(self):
        results, _ = self.trie.search_prefix("app")
        self.assertEqual([x["popularity"] for x in results], [95, 88, 82])

    def test_case_and_whitespace_normalized(self):
        results, _ = self.trie.search_prefix(" APP ")
        self.assertEqual(len(results), 3)

    def test_missing_prefix(self):
        results, _ = self.trie.search_prefix("xyz")
        self.assertEqual(results, [])

    def test_duplicate_insert_does_not_inflate_count(self):
        before = self.trie.word_count
        self.trie.insert("apple", 99)
        self.assertEqual(self.trie.word_count, before)
        results, _ = self.trie.search_prefix("app")
        self.assertEqual(results[0]["popularity"], 99)

    def test_empty_prefix_rejected(self):
        with self.assertRaises(ValueError):
            self.trie.search_prefix("  ")

    def test_linear_search_baseline(self):
        matches, stats = linear_search(self.records, "app")
        self.assertEqual(len(matches), 3)
        self.assertEqual(stats["words_checked"], 4)


if __name__ == "__main__":
    unittest.main()
