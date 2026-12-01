from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EditorialIntegrityTests(unittest.TestCase):
    def test_provenance_numbered_sections_are_contiguous(self) -> None:
        text = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")
        numbers = [int(value) for value in re.findall(r"^## (\d+)\.", text, flags=re.MULTILINE)]
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))

    def test_accessibility_gate_rejects_every_axe_violation(self) -> None:
        test_source = (ROOT / "tests" / "accessibility.test.mjs").read_text(encoding="utf-8")
        self.assertNotIn("impact === 'serious'", test_source)
        self.assertNotIn("impact === 'critical'", test_source)
        self.assertIn("summarize(result.violations)", test_source)
        self.assertIn("result.incomplete", test_source)
        self.assertIn("color-contrast", test_source)

    def test_self_review_distinguishes_violations_from_incomplete_checks(self) -> None:
        review = (ROOT / "docs" / "SELF_REVIEW.md").read_text(encoding="utf-8")
        self.assertIn("violations = 0", review)
        self.assertIn("`incomplete` 仅有 `color-contrast`", review)
        self.assertIn("人工复核", review)


if __name__ == "__main__":
    unittest.main()

