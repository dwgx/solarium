from __future__ import annotations

import json
import unittest
from pathlib import Path

from tools import release_evidence

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.2.1"
TAG = f"v{VERSION}"
RELEASE_URL = f"https://github.com/dwgx/solarium/releases/tag/{TAG}"
V120 = "v1.2.0"


class ImmutableReleaseCandidateTests(unittest.TestCase):
    def test_current_version_surfaces_are_v1_2_1(self) -> None:
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8-sig"))
        lock = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8-sig"))
        manifest = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
        codemeta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(package["version"], VERSION)
        self.assertEqual(lock["version"], VERSION)
        self.assertEqual(lock["packages"][""]["version"], VERSION)
        self.assertEqual(manifest["version"], VERSION)
        self.assertEqual(codemeta["softwareVersion"], VERSION)
        self.assertEqual(codemeta["version"], VERSION)
        self.assertEqual(codemeta["downloadUrl"], RELEASE_URL)
        self.assertEqual(graph["./"]["version"], VERSION)
        self.assertIn(f"version: {VERSION}", citation)
        self.assertIn(f'"softwareVersion": "{VERSION}"', index)
        self.assertIn(RELEASE_URL, index)
        self.assertIn(f"v{VERSION}", readme)

    def test_schema_4_records_repo_control_and_preserves_v1_2_history(self) -> None:
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["schema"], 4)
        control = receipt["repository_controls"]["release_immutability"]
        self.assertTrue(control["enabled"])
        self.assertFalse(control["enforced_by_owner"])
        self.assertEqual(control["api_version"], "2026-03-10")
        self.assertTrue(control["future_releases_only"])
        history = receipt["releases"][V120]
        self.assertEqual(history["status"], "released")
        self.assertEqual(history["release_commit"], "7279f379deae2759cdb91b02bc5b9490586bbf5e")
        self.assertFalse(history["github_release"]["immutable"])
        self.assertFalse(history["github_release"]["attestation_verified"])
        self.assertIn("no attestations", history["github_release"]["verification_error"])
        current = receipt["current_main"]
        self.assertEqual(current["version"], VERSION)
        self.assertEqual(current["release_tag"], TAG)
        self.assertEqual(current["state"], "candidate")
        self.assertIsNone(current["observed_commit"])
        self.assertIsNone(current["evidence_commit"])
        candidate = receipt["releases"][TAG]
        self.assertEqual(candidate["status"], "candidate")
        self.assertEqual(candidate["release_url"], RELEASE_URL)
        self.assertEqual(candidate["required_integrity"], {"immutable_release": True, "release_attestation": True})
        self.assertIsNone(candidate["github_release"]["immutable"])
        self.assertIsNone(candidate["github_release"]["attestation_verified"])
        status = release_evidence.release_status(ROOT)
        self.assertFalse(status["complete"])
        for missing in ("release_observation", "immutable_release", "release_attestation", "sealed_evidence_commit"):
            self.assertIn(missing, status["missing"])
        provenance = (ROOT / "docs/PROVENANCE.md").read_text(encoding="utf-8")
        self.assertIn("v1.2.0 仍按其真实历史标记", provenance)
        self.assertIn("当前候选以 GitHub Release `v1.2.1` 为目标", provenance)
        self.assertIn("尚不存在的 v1.2.1 下载链接", provenance)
        self.assertNotIn("当前候选以 GitHub Release `v1.2.0` 为目标", provenance)
        self.assertNotIn("尚不存在的 v1.2.0 下载链接", provenance)

    def test_human_process_requires_draft_publish_and_attestation(self) -> None:
        process = (ROOT / "docs/RELEASE_PROCESS.md").read_text(encoding="utf-8")
        review = (ROOT / "docs/SELF_REVIEW.md").read_text(encoding="utf-8")
        corrections = (ROOT / "docs/CORRECTIONS.md").read_text(encoding="utf-8")
        for needle in ("draft → upload → publish", "immutable: true", "gh release verify", "2026-03-10"):
            self.assertIn(needle, process)
        self.assertIn("v1.2.1", review)
        self.assertIn("v1.2.0 没有 GitHub Release attestation", review)
        self.assertIn("v1.2.0 证据封印与 Release 不可变性边界", corrections)


if __name__ == "__main__":
    unittest.main()
