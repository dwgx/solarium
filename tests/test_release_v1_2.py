from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.2.0"
TAG = f"v{VERSION}"
RELEASE_URL = f"https://github.com/dwgx/solarium/releases/tag/{TAG}"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class ReleaseV12Tests(unittest.TestCase):
    def test_current_version_surfaces_are_consistent(self) -> None:
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8-sig"))
        lock = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8-sig"))
        manifest = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
        codemeta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")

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

    def test_deployment_schema_separates_current_state_from_release_history(self) -> None:
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["schema"], 3)
        identity = receipt["archive_identity"]
        self.assertEqual(identity["repository"], "https://github.com/dwgx/solarium")
        self.assertEqual(identity["pages_url"], "https://dwgx.github.io/solarium/")
        self.assertEqual(identity["default_branch"], "main")

        current = receipt["current_main"]
        self.assertEqual(current["version"], VERSION)
        self.assertEqual(current["release_tag"], TAG)
        self.assertIn(current["state"], {"candidate", "released_observed", "released_evidence"})
        if current["state"] == "candidate":
            self.assertIsNone(current["observed_commit"])
            self.assertIsNone(current["evidence_commit"])
        elif current["state"] == "released_observed":
            self.assertRegex(current["observed_commit"], HEX40)
            self.assertIsNone(current["evidence_commit"])
        else:
            self.assertRegex(current["observed_commit"], HEX40)
            self.assertRegex(current["evidence_commit"], HEX40)

        releases = receipt["releases"]
        self.assertEqual(set(releases), {"v1.0.0", "v1.1.0", "v1.2.0"})
        self.assertEqual(releases["v1.0.0"]["status"], "released")
        self.assertEqual(releases["v1.1.0"]["status"], "released")
        self.assertEqual(
            releases["v1.1.0"]["release_commit"],
            "ebd29a4f48193b8438c8f5da02aeb770f20575ee",
        )
        self.assertEqual(releases[TAG]["version"], VERSION)
        self.assertEqual(releases[TAG]["release_url"], RELEASE_URL)
        self.assertIn(releases[TAG]["status"], {"candidate", "released"})
        if releases[TAG]["status"] == "candidate":
            self.assertIsNone(releases[TAG]["release_commit"])
            self.assertEqual(releases[TAG]["assets"], [])
        else:
            self.assertRegex(releases[TAG]["release_commit"], HEX40)
            self.assertEqual({item["name"] for item in releases[TAG]["assets"]}, {
                "SOLARIUM-Archive-Source.zip",
                "SOLARIUM-BagIt.zip",
                "SHA256SUMS.txt",
            })
            for item in releases[TAG]["assets"]:
                self.assertRegex(item["sha256"], HEX64)
                self.assertTrue(item["public_download_verified"])

        model = receipt["evidence_model"]
        self.assertTrue(model["release_commit_is_immutable"])
        self.assertEqual(model["external_observations_location"], "post-release evidence commit on main")
        self.assertIn("self-reference", model["reason"])

    def test_history_retains_v1_0_and_v1_1_public_evidence(self) -> None:
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        v10 = receipt["releases"]["v1.0.0"]
        self.assertEqual(v10["release_commit"], "6193983eec641c4f6ce40e20895a05931bf036ac")
        self.assertEqual(v10["assets"][0]["sha256"], "f5f6130d8c60755dad73f497b43d498cf38e83f6143f68a3080d3771c774df8c")
        v11 = receipt["releases"]["v1.1.0"]
        self.assertEqual(v11["release_url"], "https://github.com/dwgx/solarium/releases/tag/v1.1.0")
        self.assertEqual(v11["workflows"]["main_verify"]["conclusion"], "success")
        self.assertEqual(v11["workflows"]["pages"]["conclusion"], "success")
        self.assertTrue(v11["public_pages"]["exact_file_matches"])
        self.assertEqual(v11["assets"][0]["sha256"], "2d19885e71d6c3b691aaedd8778aa5d878eba3e5ed6eab4a74a09a2b299958fa")
        history = receipt["history"]
        self.assertEqual(history["initial_deployment"]["commit"], "0650b090cce062b8f3b882f57f244d8c2f1031f0")
        self.assertEqual(history["first_false_completion_incident"]["status"], "resolved")

    def test_rocrate_distribution_matches_candidate_or_released_state(self) -> None:
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        release = receipt["releases"][TAG]
        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        names = {
            "SOLARIUM-Archive-Source.zip",
            "SOLARIUM-BagIt.zip",
            "SHA256SUMS.txt",
        }
        expected_urls = {
            f"https://github.com/dwgx/solarium/releases/download/{TAG}/{name}": name
            for name in names
        }
        self.assertEqual(
            {item["@id"] for item in graph["./"]["distribution"]},
            set(expected_urls),
        )
        assets = {item["name"]: item for item in release["assets"]}
        for node_id, name in expected_urls.items():
            node = graph[node_id]
            if release["status"] == "candidate":
                self.assertNotIn("identifier", node)
                self.assertNotIn("contentSize", node)
                self.assertEqual(node["creativeWorkStatus"], "candidate")
            else:
                self.assertEqual(node["identifier"], f"sha256:{assets[name]['sha256']}")
                self.assertEqual(node["contentSize"], str(assets[name]["bytes"]))
                self.assertEqual(node["creativeWorkStatus"], "released")

    def test_current_human_facing_documents_identify_v1_2_without_erasing_v1_1(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        provenance = (ROOT / "docs/PROVENANCE.md").read_text(encoding="utf-8")
        review = (ROOT / "docs/SELF_REVIEW.md").read_text(encoding="utf-8")
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("v1.2.0", readme)
        self.assertIn(RELEASE_URL, readme)
        self.assertIn("v1.2.0", provenance)
        self.assertIn("## 11. v1.2.0 全量自审", provenance)
        self.assertIn("目标版本：`v1.2.0`", review)
        self.assertIn("v1.1.0 历史审计", review)
        self.assertIn("Software Heritage", review)
        self.assertIn("v1.2.0", index)
        self.assertIn("v1.1.0", review)
        self.assertIn("v1.1.0", receipt_text := (ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertIn("v1.0.0", receipt_text)

    def test_bagit_candidate_uses_v1_2_release_identity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [sys.executable, str(ROOT / "tools/package_archive.py"), "--dist", tmp],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
            with zipfile.ZipFile(Path(tmp) / "SOLARIUM-BagIt.zip") as zf:
                info = zf.read("SOLARIUM-BagIt/bag-info.txt").decode("utf-8")
            self.assertIn(f"External-Identifier: {RELEASE_URL}\n", info)
            self.assertIn(f"Bag-Group-Identifier: SOLARIUM-{TAG}\n", info)


if __name__ == "__main__":
    unittest.main()
