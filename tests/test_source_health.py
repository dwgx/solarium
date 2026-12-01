from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "data" / "source-health.json"
REPORT = ROOT / "docs" / "SOURCE_HEALTH.md"
ERRATA = ROOT / "docs" / "ARTIFACT_ERRATA.md"
ALLOWED = {"healthy", "redirected", "retrieval_limited", "changed", "unavailable", "unchecked"}

EXPECTED_FINITE_LIGHT_URLS = {
    "https://arxiv.org/abs/1706.03762",
    "https://openai.com/index/language-unsupervised/",
    "https://openai.com/index/better-language-models/",
    "https://openai.com/index/language-models-are-few-shot-learners/",
    "https://openai.com/index/instruction-following/",
    "https://openai.com/index/previewing-gpt-5-6-sol/",
    "https://openai.com/index/gpt-5-6/",
    "https://developers.openai.com/api/docs/models/gpt-5.6-sol",
    "https://openai.com/index/improving-gpt-5-6-sol-in-chatgpt/",
    "https://deploymentsafety.openai.com/gpt-5-6",
    "https://help.openai.com/en/articles/9624314-model-release-notes",
    "https://x.com/ChatGPT/status/2124981905380569283",
    "https://x.com/ChatGPT/status/2124988211621707815",
    "https://developers.openai.com/api/docs/deprecations",
    "https://model-spec.openai.com/2025-12-18.html",
}


class SourceHealthTests(unittest.TestCase):
    def test_ledger_covers_every_finite_light_primary_source(self) -> None:
        data = json.loads(LEDGER.read_text(encoding="utf-8"))
        self.assertEqual(data["schema"], 1)
        self.assertEqual(data["scope"], "finite-light-primary-sources")
        self.assertRegex(data["checked_at"], r"^2026-12-01T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")
        entries = data["sources"]
        self.assertEqual(len(entries), len(EXPECTED_FINITE_LIGHT_URLS))
        self.assertEqual({item["original_url"] for item in entries}, EXPECTED_FINITE_LIGHT_URLS)
        self.assertEqual(len({item["id"] for item in entries}), len(entries))
        for item in entries:
            self.assertRegex(item["id"], r"^FL-S\d{2}$")
            self.assertIn(item["status"], ALLOWED)
            self.assertIn(item["source_class"], {"paper", "official_product", "official_docs", "official_social", "official_policy"})
            self.assertTrue(item["title"].strip())
            self.assertIn(urlparse(item["original_url"]).scheme, {"http", "https"})
            self.assertIn(urlparse(item["effective_url"]).scheme, {"http", "https"})
            self.assertTrue(item["observed_evidence"].strip())
            self.assertTrue(item["interpretation"].strip())

    def test_redirect_and_live_page_changes_are_recorded_without_rewriting_history(self) -> None:
        data = json.loads(LEDGER.read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in data["sources"]}
        self.assertEqual(by_id["FL-S06"]["status"], "redirected")
        self.assertEqual(by_id["FL-S06"]["effective_url"], "https://openai.com/index/gpt-5-6/")
        self.assertEqual(by_id["FL-S11"]["status"], "changed")
        self.assertIn("Daybreak Blue", by_id["FL-S11"]["observed_evidence"])
        self.assertIn("UAE inference residency", by_id["FL-S11"]["observed_evidence"])
        self.assertEqual(by_id["FL-S14"]["status"], "healthy")
        self.assertIn("not list GPT-5.6 Sol", by_id["FL-S14"]["observed_evidence"])
        self.assertEqual(by_id["FL-S15"]["status"], "healthy")
        self.assertIn("historical reference", by_id["FL-S15"]["observed_evidence"])

    def test_x_sources_are_not_mislabeled_dead_when_independent_fetch_succeeded(self) -> None:
        data = json.loads(LEDGER.read_text(encoding="utf-8"))
        x_items = [item for item in data["sources"] if urlparse(item["original_url"]).netloc == "x.com"]
        self.assertEqual(len(x_items), 2)
        for item in x_items:
            self.assertIn(item["status"], {"healthy", "retrieval_limited"})
            self.assertNotEqual(item["status"], "unavailable")
            self.assertIn("independent content fetch", item["interpretation"])

    def test_generated_markdown_is_in_sync(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "check_sources.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("source health report is current", result.stdout)

    def test_errata_records_retirement_clarifications_and_immutability(self) -> None:
        text = ERRATA.read_text(encoding="utf-8")
        self.assertIn("Daybreak Blue", text)
        self.assertIn("UAE inference residency", text)
        self.assertIn("API deprecations", text)
        self.assertIn("FL-S11", text)
        self.assertIn("FL-S14", text)
        self.assertIn("不修改原作字节", text)

        manifest = json.loads((ROOT / "data" / "artifacts.json").read_text(encoding="utf-8"))
        expected = {item["path"]: item["sha256"] for item in manifest["artifacts"]}
        for relative in ("artifacts/finite-light.html", "artifacts/model-behavior-observatory.html"):
            digest = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
            self.assertEqual(digest, expected[relative])

    def test_source_health_records_are_discoverable_and_preserved(self) -> None:
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="docs/SOURCE_HEALTH.md"', index)
        self.assertIn('href="docs/ARTIFACT_ERRATA.md"', index)
        worker = (ROOT / "sw.js").read_text(encoding="utf-8")
        for path in ("./data/source-health.json", "./docs/SOURCE_HEALTH.md", "./docs/ARTIFACT_ERRATA.md"):
            self.assertIn(path, worker)
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("https://dwgx.github.io/solarium/data/source-health.json", sitemap)
        self.assertIn("https://dwgx.github.io/solarium/docs/SOURCE_HEALTH.md", sitemap)
        self.assertIn("https://dwgx.github.io/solarium/docs/ARTIFACT_ERRATA.md", sitemap)
        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        parts = {item["@id"] for item in graph["./"]["hasPart"]}
        for item_id in ("./data/source-health.json", "./docs/SOURCE_HEALTH.md", "./docs/ARTIFACT_ERRATA.md"):
            self.assertIn(item_id, graph)
            self.assertIn(item_id, parts)


if __name__ == "__main__":
    unittest.main()
