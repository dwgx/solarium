from __future__ import annotations

import json
import unittest
from pathlib import Path

from tools import build_ro_crate
from tools.archive_bytes import canonical_size, stable_path_key

ROOT = Path(__file__).resolve().parents[1]
MIT = "https://spdx.org/licenses/MIT.html"
CC_BY = "https://creativecommons.org/licenses/by/4.0/"


def types(entity: dict) -> set[str]:
    value = entity.get("@type", [])
    return {value} if isinstance(value, str) else set(value)


class RoCrateV13Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        self.graph = {item["@id"]: item for item in self.crate["@graph"]}

    def test_builder_is_deterministic_and_checked_in_metadata_is_current(self) -> None:
        first = build_ro_crate.build_metadata(ROOT)
        second = build_ro_crate.build_metadata(ROOT)
        self.assertEqual(first, second)
        self.assertEqual(self.crate, first)

    def test_descriptor_uses_1_3_and_root_does_not_claim_base_profile(self) -> None:
        self.assertEqual(self.crate["@context"], "https://w3id.org/ro/crate/1.3/context")
        descriptor = self.graph["ro-crate-metadata.json"]
        self.assertEqual(descriptor["conformsTo"]["@id"], "https://w3id.org/ro/crate/1.3")
        self.assertNotIn("conformsTo", self.graph["./"])

    def test_session_is_a_contribution_record_not_software(self) -> None:
        session = self.graph["#gpt-5-6-sol-session"]
        self.assertIn("CreativeWork", types(session))
        self.assertNotIn("SoftwareApplication", types(session))
        self.assertIn("not repository owner", session["description"])

    def test_local_data_entities_use_explicit_relative_ids_and_file_metadata(self) -> None:
        root_parts = {item["@id"] for item in self.graph["./"]["hasPart"]}
        for identifier, entity in self.graph.items():
            if not identifier.startswith("./") or identifier == "./":
                continue
            target = ROOT / identifier.removeprefix("./")
            self.assertTrue(target.exists(), identifier)
            entity_types = types(entity)
            if target.is_file():
                self.assertIn("File", entity_types, identifier)
                self.assertEqual(entity["contentSize"], str(canonical_size(target)), identifier)
                self.assertTrue(entity.get("name"), identifier)
                self.assertTrue(entity.get("description"), identifier)
            else:
                self.assertIn("Dataset", entity_types, identifier)
                self.assertTrue(entity.get("hasPart"), identifier)
            if identifier.count("/") <= 1 or identifier.startswith("./artifacts/") or identifier.startswith("./data/") or identifier.startswith("./docs/") or identifier.startswith("./assets/"):
                self.assertIn(identifier, root_parts, identifier)

    def test_collection_members_use_platform_independent_order(self) -> None:
        for dataset_id in (
            "./collections/finite-light-source/",
            "./collections/model-behavior-observatory/",
        ):
            members = [item["@id"] for item in self.graph[dataset_id]["hasPart"]]
            self.assertEqual(members, sorted(members, key=stable_path_key), dataset_id)

    def test_license_entities_are_absolute_described_creative_works(self) -> None:
        for identifier in (MIT, CC_BY):
            entity = self.graph[identifier]
            self.assertIn("CreativeWork", types(entity))
            self.assertTrue(entity.get("name"))
            self.assertTrue(entity.get("description"))
        for identifier, entity in self.graph.items():
            if identifier.startswith("./") and identifier != "./" and "license" in entity:
                values = entity["license"] if isinstance(entity["license"], list) else [entity["license"]]
                self.assertTrue(all(value["@id"] in {MIT, CC_BY} for value in values), identifier)

    def test_release_distributions_are_absolute_entities_and_contextual_links_are_described(self) -> None:
        tag = "v" + json.loads((ROOT / "package.json").read_text(encoding="utf-8-sig"))["version"]
        expected = {
            f"https://github.com/dwgx/solarium/releases/download/{tag}/SOLARIUM-Archive-Source.zip",
            f"https://github.com/dwgx/solarium/releases/download/{tag}/SOLARIUM-BagIt.zip",
            f"https://github.com/dwgx/solarium/releases/download/{tag}/SHA256SUMS.txt",
        }
        distributions = {item["@id"] for item in self.graph["./"]["distribution"]}
        self.assertEqual(distributions, expected)
        for identifier in expected:
            entity = self.graph[identifier]
            self.assertIn("DataDownload", types(entity))
            self.assertTrue(entity.get("name"))
            self.assertTrue(entity.get("description"))
            if entity["creativeWorkStatus"] == "candidate":
                self.assertNotIn("datePublished", entity)
        for identifier in (
            "https://github.com/dwgx",
            "https://github.com/dwgx/solarium",
            "https://github.com/dwgx/solarium/issues",
            "https://dwgx.github.io/solarium/",
            "https://www.rfc-editor.org/rfc/rfc8493",
        ):
            self.assertIn(identifier, self.graph)
            self.assertTrue(self.graph[identifier].get("@type"), identifier)
            self.assertTrue(self.graph[identifier].get("name"), identifier)


if __name__ == "__main__":
    unittest.main()
