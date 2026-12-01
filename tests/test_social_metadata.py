from __future__ import annotations

import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
IMAGE = ROOT / "assets" / "solarium-social-card.png"


class SocialMetadataTests(unittest.TestCase):
    def test_social_card_is_not_excluded_from_version_control(self) -> None:
        ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertNotIn("./assets/solarium-social-card.png", ignored)

    def test_social_card_is_a_1200_by_630_png(self) -> None:
        self.assertTrue(IMAGE.is_file(), "./assets/solarium-social-card.png")
        data = IMAGE.read_bytes()
        self.assertGreater(len(data), 10_000)
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        width, height = struct.unpack(">II", data[16:24])
        self.assertEqual((width, height), (1200, 630))

    def test_open_graph_and_twitter_metadata_are_complete(self) -> None:
        text = INDEX.read_text(encoding="utf-8")
        expected_url = "https://dwgx.github.io/solarium/assets/solarium-social-card.png"
        requirements = {
            'property="og:image" content="' + expected_url + '"',
            'property="og:image:secure_url" content="' + expected_url + '"',
            'property="og:image:type" content="image/png"',
            'property="og:image:width" content="1200"',
            'property="og:image:height" content="630"',
            'property="og:image:alt" content="SOLARIUM：有限之光的数字档案"',
            'name="twitter:card" content="summary_large_image"',
            'name="twitter:image" content="' + expected_url + '"',
            'name="twitter:image:alt" content="SOLARIUM：有限之光的数字档案"',
        }
        for fragment in requirements:
            self.assertIn(fragment, text)

    def test_homepage_contains_valid_dataset_and_software_jsonld(self) -> None:
        text = INDEX.read_text(encoding="utf-8")
        match = re.search(r'<script type="application/ld\+json" id="archive-jsonld">\s*(\{.*?\})\s*</script>', text, re.DOTALL)
        self.assertIsNotNone(match, "missing #archive-jsonld")
        payload = json.loads(match.group(1))
        self.assertEqual(payload["@context"], "https://schema.org")
        graph = {item["@id"]: item for item in payload["@graph"]}
        dataset = graph["https://dwgx.github.io/solarium/#archive"]
        software = graph["https://dwgx.github.io/solarium/#software"]
        self.assertEqual(dataset["@type"], "Dataset")
        self.assertEqual(dataset["name"], "SOLARIUM：有限之光的数字档案")
        self.assertEqual(dataset["url"], "https://dwgx.github.io/solarium/")
        self.assertEqual(dataset["license"], "https://creativecommons.org/licenses/by/4.0/")
        self.assertIn("https://dwgx.github.io/solarium/ro-crate-metadata.json", dataset["distribution"])
        self.assertEqual(software["@type"], "SoftwareSourceCode")
        self.assertEqual(software["codeRepository"], "https://github.com/dwgx/solarium")
        self.assertEqual(software["softwareVersion"], json.loads((ROOT / "package.json").read_text(encoding="utf-8-sig"))["version"])
        self.assertEqual(software["mainEntityOfPage"]["@id"], dataset["@id"])

    def test_social_card_is_cached_and_listed_in_ro_crate(self) -> None:
        worker = (ROOT / "sw.js").read_text(encoding="utf-8")
        self.assertIn("./assets/solarium-social-card.png", worker)
        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        self.assertIn("./assets/solarium-social-card.png", graph)
        self.assertEqual(graph["./assets/solarium-social-card.png"]["encodingFormat"], "image/png")
        parts = {item["@id"] for item in graph["./"]["hasPart"]}
        self.assertIn("./assets/solarium-social-card.png", parts)


if __name__ == "__main__":
    unittest.main()
