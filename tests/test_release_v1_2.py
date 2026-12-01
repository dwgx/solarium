from __future__ import annotations

import json
import unittest
from pathlib import Path

from tools import release_evidence

ROOT = Path(__file__).resolve().parents[1]
TAG = "v1.2.0"


class ReleaseV12HistoryTests(unittest.TestCase):
    def test_v1_2_release_history_is_sealed_and_unchanged(self) -> None:
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        release = receipt["releases"][TAG]
        self.assertEqual(release["version"], "1.2.0")
        self.assertEqual(release["status"], "released")
        self.assertEqual(release["release_commit"], "7279f379deae2759cdb91b02bc5b9490586bbf5e")
        self.assertEqual(release["evidence_commit"], "626029b38e8cb25c354cd0383042f18c59a50c04")
        self.assertTrue(release_evidence.release_status(ROOT, TAG)["complete"])

    def test_older_release_and_initial_deployment_history_remain(self) -> None:
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(set(receipt["releases"]), {"v1.0.0", "v1.1.0", "v1.2.0", "v1.2.1"})
        self.assertEqual(receipt["releases"]["v1.0.0"]["release_commit"], "6193983eec641c4f6ce40e20895a05931bf036ac")
        self.assertEqual(receipt["releases"]["v1.1.0"]["release_commit"], "ebd29a4f48193b8438c8f5da02aeb770f20575ee")
        self.assertEqual(receipt["history"]["initial_deployment"]["commit"], "0650b090cce062b8f3b882f57f244d8c2f1031f0")

    def test_human_documents_retain_v1_2_evidence_history(self) -> None:
        review = (ROOT / "docs/SELF_REVIEW.md").read_text(encoding="utf-8")
        provenance = (ROOT / "docs/PROVENANCE.md").read_text(encoding="utf-8")
        corrections = (ROOT / "docs/CORRECTIONS.md").read_text(encoding="utf-8")
        self.assertIn("## 11. v1.2.0 全量自审", review)
        self.assertIn("## 11. v1.2.0 全量自审", provenance)
        self.assertIn("626029b38e8cb25c354cd0383042f18c59a50c04", review)
        self.assertIn("v1.2.0 证据封印与 Release 不可变性边界", corrections)


if __name__ == "__main__":
    unittest.main()
