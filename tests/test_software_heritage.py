from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "data" / "software-heritage.json"
DOC = ROOT / "docs" / "PRESERVATION.md"
ALLOWED = {"not_submitted", "pending", "succeeded", "failed", "rate_limited", "rejected"}


class SoftwareHeritageTests(unittest.TestCase):
    def test_record_is_honest_and_never_invents_a_swhid(self) -> None:
        data = json.loads(RECORD.read_text(encoding="utf-8"))
        self.assertEqual(data["schema"], 1)
        self.assertEqual(data["provider"], "Software Heritage")
        self.assertEqual(data["origin_url"], "https://github.com/dwgx/solarium")
        self.assertEqual(data["visit_type"], "git")
        self.assertIn(data["status"], ALLOWED)
        self.assertEqual(data["api_endpoint"], "https://archive.softwareheritage.org/api/1/origin/save/")
        self.assertEqual(data["official_documentation"], "https://archive.softwareheritage.org/api/1/origin/save/doc/")
        attempts = data["attempts"]
        self.assertIsInstance(attempts, list)
        for attempt in attempts:
            self.assertIn(attempt["status"], ALLOWED - {"not_submitted"})
            self.assertRegex(attempt["checked_at"], r"^2026-12-01T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")
            if attempt["status"] == "succeeded":
                self.assertIsInstance(attempt["request_id"], int)
                self.assertRegex(attempt["snapshot_swhid"], r"^swh:1:snp:[0-9a-f]{40}$")
                self.assertIn(attempt["snapshot_swhid"], attempt["snapshot_url"])
                self.assertTrue(attempt["request_url"].startswith("https://archive.softwareheritage.org/api/1/origin/save/"))
            else:
                self.assertIsNone(attempt.get("snapshot_swhid"))
        latest = data["latest"]
        if data["status"] == "succeeded":
            self.assertRegex(latest["snapshot_swhid"], r"^swh:1:snp:[0-9a-f]{40}$")
        else:
            self.assertIsNone(latest.get("snapshot_swhid"))

    def test_post_merge_snapshot_captures_the_v1_2_release_commit(self) -> None:
        data = json.loads(RECORD.read_text(encoding="utf-8"))
        deployment = json.loads((ROOT / "data" / "deployment.json").read_text(encoding="utf-8"))
        release = deployment["releases"]["v1.2.0"]
        latest = data["latest"]
        self.assertGreaterEqual(len(data["attempts"]), 2)
        self.assertEqual(latest["request_id"], 2712598)
        self.assertEqual(latest["verified_main_revision"], release["release_commit"])
        self.assertEqual(
            latest["verified_main_revision_url"],
            f"https://archive.softwareheritage.org/api/1/revision/{release['release_commit']}/",
        )
        self.assertEqual(latest["snapshot_swhid"], "swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41")
        codemeta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
        self.assertEqual(codemeta["archivedAt"], latest["snapshot_url"])
        text = DOC.read_text(encoding="utf-8")
        self.assertIn(str(latest["request_id"]), text)
        self.assertIn(latest["verified_main_revision"], text)
        self.assertIn("第一次请求", text)

    def test_v1_2_1_follow_up_is_pending_without_invented_snapshot(self) -> None:
        data = json.loads(RECORD.read_text(encoding="utf-8"))
        follow_up = data["current_follow_up"]
        self.assertEqual(follow_up["status"], "pending")
        self.assertEqual(follow_up["request_id"], 2713091)
        self.assertEqual(follow_up["save_request_status"], "accepted")
        self.assertEqual(follow_up["save_task_status"], "scheduled")
        self.assertIsNone(follow_up["snapshot_swhid"])
        self.assertIsNone(follow_up["snapshot_url"])
        self.assertEqual(data["latest"]["snapshot_swhid"], "swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41")
        self.assertEqual(data["attempts"][-1]["request_id"], 2713091)
        self.assertEqual(data["attempts"][-1]["status"], "pending")
        deployment = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(deployment["preservation"]["software_heritage_status"], follow_up["status"])
        self.assertEqual(deployment["preservation"]["software_heritage_request_id"], follow_up["request_id"])

    def test_preservation_document_matches_machine_state(self) -> None:
        data = json.loads(RECORD.read_text(encoding="utf-8"))
        text = DOC.read_text(encoding="utf-8")
        self.assertIn("Save Code Now", text)
        self.assertIn(data["status"], text)
        self.assertIn(data["origin_url"], text)
        self.assertIn("SWHID 只在 API 实际返回后记录", text)
        if data["status"] == "succeeded":
            self.assertIn(data["latest"]["snapshot_swhid"], text)

    def test_website_rocrate_and_codemeta_expose_only_observed_preservation(self) -> None:
        data = json.loads(RECORD.read_text(encoding="utf-8"))
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="docs/PRESERVATION.md"', index)
        self.assertIn('href="data/software-heritage.json"', index)
        worker = (ROOT / "sw.js").read_text(encoding="utf-8")
        self.assertIn("./data/software-heritage.json", worker)
        self.assertIn("./docs/PRESERVATION.md", worker)
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("https://dwgx.github.io/solarium/data/software-heritage.json", sitemap)
        self.assertIn("https://dwgx.github.io/solarium/docs/PRESERVATION.md", sitemap)

        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        parts = {item["@id"] for item in graph["./"]["hasPart"]}
        for item_id in ("./data/software-heritage.json", "./docs/PRESERVATION.md"):
            self.assertIn(item_id, graph)
            self.assertIn(item_id, parts)

        codemeta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
        archived = codemeta.get("archivedAt")
        if data["status"] == "succeeded":
            self.assertIn(data["latest"]["snapshot_swhid"], archived)
        else:
            self.assertIsNone(archived)

    def test_deployment_receipt_references_preservation_record(self) -> None:
        deployment = json.loads((ROOT / "data" / "deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(deployment["preservation"]["record"], "data/software-heritage.json")
        data = json.loads(RECORD.read_text(encoding="utf-8"))
        expected_status = data.get("current_follow_up", {}).get("status", data["status"])
        self.assertEqual(deployment["preservation"]["software_heritage_status"], expected_status)


if __name__ == "__main__":
    unittest.main()
