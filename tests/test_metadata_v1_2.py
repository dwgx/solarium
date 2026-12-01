from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CodeMetaTests(unittest.TestCase):
    def test_codemeta_v4_describes_the_current_software_release(self) -> None:
        path = ROOT / "codemeta.json"
        self.assertTrue(path.is_file(), "codemeta.json")
        metadata = json.loads(path.read_text(encoding="utf-8"))
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["@context"], "https://w3id.org/codemeta/4.0")
        self.assertEqual(metadata["@type"], "SoftwareSourceCode")
        self.assertEqual(metadata["name"], "SOLARIUM")
        self.assertEqual(metadata["softwareVersion"], package["version"])
        self.assertEqual(metadata["version"], package["version"])
        self.assertEqual(metadata["codeRepository"], "https://github.com/dwgx/solarium")
        self.assertEqual(metadata["url"], "https://dwgx.github.io/solarium/")
        self.assertEqual(metadata["issueTracker"], "https://github.com/dwgx/solarium/issues")
        self.assertEqual(metadata["continuousIntegration"], "https://github.com/dwgx/solarium/actions/workflows/verify.yml")
        self.assertEqual(metadata["readme"], "https://github.com/dwgx/solarium/blob/main/README.md")
        self.assertEqual(metadata["buildInstructions"], "https://github.com/dwgx/solarium#隔离的可复现验证")
        self.assertIn("JavaScript", metadata["programmingLanguage"])
        self.assertIn("Python", metadata["programmingLanguage"])
        self.assertEqual(metadata["developmentStatus"], "active")
        self.assertEqual(metadata["license"], [
            "https://spdx.org/licenses/MIT.html",
            "https://creativecommons.org/licenses/by/4.0/",
        ])
        self.assertEqual(metadata["author"]["name"], "DWGX")
        self.assertIn("GPT-5.6 Sol session", metadata["creditText"])
        self.assertIn("not repository owner", metadata["creditText"])

    def test_codemeta_is_discoverable_and_preserved(self) -> None:
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('rel="alternate" type="application/ld+json" href="codemeta.json"', index)
        self.assertIn('href="codemeta.json"', index)
        worker = (ROOT / "sw.js").read_text(encoding="utf-8")
        self.assertIn("./codemeta.json", worker)
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("https://dwgx.github.io/solarium/codemeta.json", sitemap)

        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        parts = {item["@id"] for item in graph["./"]["hasPart"]}
        self.assertIn("codemeta.json", parts)
        self.assertEqual(graph["codemeta.json"]["@type"], ["CreativeWork", "MediaObject"])
        self.assertEqual(graph["codemeta.json"]["encodingFormat"], "application/ld+json")

    def test_codemeta_release_link_matches_current_version(self) -> None:
        metadata = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
        version = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
        expected = f"https://github.com/dwgx/solarium/releases/tag/v{version}"
        self.assertEqual(metadata["downloadUrl"], expected)
        self.assertEqual(metadata["releaseNotes"], expected)


if __name__ == "__main__":
    unittest.main()

