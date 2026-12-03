import unittest

try:
    from backend.app import app
except ModuleNotFoundError as exc:
    if exc.name == "flask":
        raise unittest.SkipTest("Install project dependencies with: python -m pip install -r requirements.txt")
    raise


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    def test_search_returns_sorted_results(self):
        response = self.client.get("/api/search?prefix=app")
        self.assertEqual(response.status_code, 200)
        self.assertGreater(response.json["total_matches"], 0)
        scores = [x["popularity"] for x in response.json["suggestions"]]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_missing_prefix(self):
        self.assertEqual(self.client.get("/api/search").status_code, 400)

    def test_empty_prefix(self):
        self.assertEqual(self.client.get("/api/search?prefix=%20").status_code, 400)

    def test_invalid_characters(self):
        self.assertEqual(self.client.get("/api/search?prefix=a1").status_code, 400)

    def test_no_match(self):
        response = self.client.get("/api/search?prefix=zzzznotaword")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["suggestions"], [])

    def test_frontend_served(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Autocomplete Engine", response.data)


if __name__ == "__main__":
    unittest.main()
