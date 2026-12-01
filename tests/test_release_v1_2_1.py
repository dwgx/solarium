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
EVIDENCE_COMMIT = "d59d4f97c4826ebe97cee29e5299193068647604"


class ImmutableReleaseSealedTests(unittest.TestCase):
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
        self.assertNotIn("v1.2.1 candidate", readme)
        self.assertIn(f"Release: <{RELEASE_URL}>", readme)
        self.assertNotIn("发布后可用", index)
        self.assertNotIn("当前页面仍是候选态", index)
        self.assertIn("released_evidence", index)
        self.assertIn(f'href="https://github.com/dwgx/solarium/commit/{EVIDENCE_COMMIT}"', index)
        self.assertIn(">d59d4f97…</code></a>", index)
        self.assertNotIn("只剩证据提交封印", index)
        self.assertIn("released_evidence", readme)

    def test_schema_4_records_immutable_release_and_preserves_v1_2_history(self) -> None:
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["schema"], 4)
        control = receipt["repository_controls"]["release_immutability"]
        self.assertTrue(control["enabled"])
        self.assertFalse(control["enforced_by_owner"])
        self.assertEqual(control["api_version"], "2026-03-10")
        history = receipt["releases"][V120]
        self.assertEqual(history["release_commit"], "7279f379deae2759cdb91b02bc5b9490586bbf5e")
        self.assertFalse(history["github_release"]["immutable"])
        self.assertFalse(history["github_release"]["attestation_verified"])

        current = receipt["current_main"]
        self.assertEqual(current["version"], VERSION)
        self.assertEqual(current["release_tag"], TAG)
        self.assertEqual(current["state"], "released_evidence")
        self.assertEqual(current["observed_commit"], "300007aa6ab7d4e861064908c465e6c7e4034ab4")
        self.assertEqual(current["evidence_commit"], EVIDENCE_COMMIT)
        self.assertIn(EVIDENCE_COMMIT, current["note"])

        release = receipt["releases"][TAG]
        self.assertEqual(release["status"], "released")
        self.assertEqual(release["release_commit"], current["observed_commit"])
        self.assertEqual(release["release_url"], RELEASE_URL)
        self.assertEqual(release["evidence_commit"], EVIDENCE_COMMIT)
        self.assertEqual(len(release["assets"]), 3)
        self.assertTrue(all(item["public_download_verified"] for item in release["assets"]))
        self.assertTrue(release["github_release"]["immutable"])
        self.assertTrue(release["github_release"]["attestation_verified"])
        self.assertEqual(release["github_release"]["release_id"], 465144849)
        self.assertEqual(release["github_release"]["attested_commit"], release["release_commit"])
        self.assertEqual(release["software_heritage_follow_up"]["status"], "succeeded")
        self.assertEqual(release["software_heritage_follow_up"]["request_id"], 2713091)
        self.assertEqual(
            release["software_heritage_follow_up"]["snapshot_swhid"],
            "swh:1:snp:656fcda3703e159f9f7cc0fbc0da486ecddee43c",
        )
        self.assertEqual(
            release["software_heritage_follow_up"]["verified_main_revision"],
            release["release_commit"],
        )

        status = release_evidence.release_status(ROOT)
        self.assertTrue(status["complete"])
        self.assertEqual(status["state"], "released_evidence")
        self.assertEqual(status["missing"], [])
        self.assertEqual(status["evidence_commit"], EVIDENCE_COMMIT)

        provenance = (ROOT / "docs/PROVENANCE.md").read_text(encoding="utf-8")
        self.assertIn("v1.2.0 仍按其真实历史标记", provenance)
        self.assertIn("v1.2.1 已按", provenance)
        self.assertIn("immutable: true", provenance)
        self.assertIn("gh release verify v1.2.1", provenance)
        self.assertIn("released_evidence", provenance)
        self.assertIn(EVIDENCE_COMMIT, provenance)

    def test_human_process_requires_draft_publish_and_attestation(self) -> None:
        process = (ROOT / "docs/RELEASE_PROCESS.md").read_text(encoding="utf-8")
        review = (ROOT / "docs/SELF_REVIEW.md").read_text(encoding="utf-8")
        corrections = (ROOT / "docs/CORRECTIONS.md").read_text(encoding="utf-8")
        for needle in ("draft → upload → publish", "immutable: true", "gh release verify", "2026-03-10"):
            self.assertIn(needle, process)
        self.assertIn("v1.2.1", review)
        self.assertIn("v1.2.0 没有 GitHub Release attestation", review)
        self.assertIn("v1.2.0 证据封印与 Release 不可变性边界", corrections)
        self.assertIn("v1.2.1 证据封印", corrections)
        self.assertIn(EVIDENCE_COMMIT, corrections)
        self.assertIn(EVIDENCE_COMMIT, review)


if __name__ == "__main__":
    unittest.main()
