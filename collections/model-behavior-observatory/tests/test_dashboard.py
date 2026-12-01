import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.path = ROOT / "index.html"
        self.html = self.path.read_text(encoding="utf-8")

    def test_dashboard_has_required_regions(self):
        for element_id in [
            "summary-cards",
            "category-grid",
            "case-table-body",
            "model-filter",
            "category-filter",
            "status-filter",
            "scored-file",
        ]:
            self.assertIn(f'id="{element_id}"', self.html)

    def test_embedded_data_is_valid_json(self):
        match = re.search(
            r'<script id="embedded-data" type="application/json">(.*?)</script>',
            self.html,
            flags=re.S,
        )
        self.assertIsNotNone(match)
        payload = json.loads(match.group(1))
        self.assertGreaterEqual(len(payload["cases"]), 50)
        self.assertGreaterEqual(len(payload["rows"]), 40)

    def test_no_external_runtime_dependencies(self):
        self.assertNotRegex(self.html, r'<script[^>]+src=["\']https?://')
        self.assertNotRegex(self.html, r'<link[^>]+href=["\']https?://')


if __name__ == "__main__":
    unittest.main()
