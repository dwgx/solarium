from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path

import bagit as bagit_lib

from tools.archive_bytes import canonical_bytes, stable_path_key

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = json.loads((ROOT / "package.json").read_text(encoding="utf-8-sig"))
CURRENT_VERSION = PACKAGE["version"]
CURRENT_TAG = f"v{CURRENT_VERSION}"
CURRENT_RELEASE_URL = f"https://github.com/dwgx/solarium/releases/tag/{CURRENT_TAG}"
EVIDENCE_COMMIT = "d59d4f97c4826ebe97cee29e5299193068647604"


class PreservationMetadataTests(unittest.TestCase):
    def test_ro_crate_describes_archive_and_contributors(self) -> None:
        path = ROOT / "ro-crate-metadata.json"
        self.assertTrue(path.is_file(), "ro-crate-metadata.json")
        crate = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(crate["@context"], "https://w3id.org/ro/crate/1.3/context")
        graph = {item["@id"]: item for item in crate["@graph"]}
        metadata = graph["ro-crate-metadata.json"]
        self.assertEqual(metadata["about"]["@id"], "./")
        self.assertEqual(metadata["conformsTo"]["@id"], "https://w3id.org/ro/crate/1.3")
        dataset = graph["./"]
        self.assertIn("Dataset", dataset["@type"])
        self.assertEqual(dataset["version"], CURRENT_VERSION)
        self.assertEqual(dataset["creator"]["@id"], "#dwgx")
        self.assertEqual(dataset["contributor"]["@id"], "#gpt-5-6-sol-session")
        distributions = {item["@id"] for item in dataset["distribution"]}
        expected_names = {
            f"https://github.com/dwgx/solarium/releases/download/{CURRENT_TAG}/SOLARIUM-Archive-Source.zip": "SOLARIUM-Archive-Source.zip",
            f"https://github.com/dwgx/solarium/releases/download/{CURRENT_TAG}/SOLARIUM-BagIt.zip": "SOLARIUM-BagIt.zip",
            f"https://github.com/dwgx/solarium/releases/download/{CURRENT_TAG}/SHA256SUMS.txt": "SHA256SUMS.txt",
        }
        self.assertEqual(distributions, set(expected_names))
        for node_id in expected_names:
            self.assertIn(graph[node_id]["creativeWorkStatus"], {"candidate", "released"})
        bagit_id = f"https://github.com/dwgx/solarium/releases/download/{CURRENT_TAG}/SOLARIUM-BagIt.zip"
        self.assertEqual(
            graph[bagit_id]["citation"]["@id"],
            "https://www.rfc-editor.org/rfc/rfc8493",
        )
        parts = {item["@id"] for item in dataset["hasPart"]}
        self.assertTrue({
            "./artifacts/finite-light.html",
            "./artifacts/model-behavior-observatory.html",
            "./data/artifacts.json",
            "./data/deployment.json",
            "./docs/CORRECTIONS.md",
            "./docs/PLUGIN_WISHLIST.md",
            "./codemeta.json",
            "./data/source-health.json",
            "./data/software-heritage.json",
        }.issubset(parts))
        self.assertEqual(graph["#dwgx"]["@type"], "Person")
        self.assertEqual(graph["#gpt-5-6-sol-session"]["@type"], "CreativeWork")
        self.assertIn("not repository owner", graph["#gpt-5-6-sol-session"]["description"])

    def test_citation_and_ro_crate_use_valid_compacted_metadata(self) -> None:
        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertNotIn('given-names: ""', citation)
        self.assertIn('name: "GPT-5.6 Sol session"', citation)
        self.assertIn(f"version: {CURRENT_VERSION}", citation)

        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        root = graph["./"]
        self.assertEqual(root["author"]["@id"], "#dwgx")
        self.assertEqual(root["publisher"]["@id"], "#solarium-project")
        self.assertEqual(graph["#solarium-project"]["@type"], "Organization")
        self.assertEqual(graph["#solarium-project"]["url"]["@id"], "https://dwgx.github.io/solarium/")
        self.assertIn("not a separate legal entity", graph["#solarium-project"]["description"])
        self.assertEqual(graph["#dwgx"]["affiliation"]["@id"], "#solarium-project")
        self.assertNotIn("conformsTo", root)

        for item in crate["@graph"]:
            self.assertNotIn("sha256", item, item.get("@id"))
        for artifact_id in (
            "./artifacts/finite-light.html",
            "./artifacts/model-behavior-observatory.html",
        ):
            self.assertRegex(graph[artifact_id]["identifier"], r"^sha256:[0-9a-f]{64}$")

    def test_metadata_validation_dependencies_are_pinned(self) -> None:
        requirements = (ROOT / "requirements-metadata.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(
            requirements,
            [
                "bagit==1.9.0",
                "cffconvert==2.0.0",
                "roc-validator==0.14.0",
            ],
        )

    def test_packager_builds_reproducible_source_and_valid_bagit_archives(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            command = [
                sys.executable,
                str(ROOT / "tools" / "package_archive.py"),
                "--dist",
                str(output),
            ]
            subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True)
            source = output / "SOLARIUM-Archive-Source.zip"
            bag = output / "SOLARIUM-BagIt.zip"
            sums = output / "SHA256SUMS.txt"
            self.assertTrue(source.is_file())
            self.assertTrue(bag.is_file())
            self.assertTrue(sums.is_file())

            declared = {}
            for line in sums.read_text(encoding="utf-8").splitlines():
                digest, name = line.split("  ", 1)
                declared[name] = digest
            self.assertEqual(declared[source.name], hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertEqual(declared[bag.name], hashlib.sha256(bag.read_bytes()).hexdigest())

            with zipfile.ZipFile(source) as source_zip:
                source_names = source_zip.namelist()
                self.assertEqual(source_names, sorted(source_names, key=stable_path_key))
                self.assertEqual(
                    source_zip.read("data/deployment.json"),
                    canonical_bytes(ROOT / "data/deployment.json"),
                )
                self.assertEqual(
                    source_zip.read("CITATION.cff"),
                    canonical_bytes(ROOT / "CITATION.cff"),
                )

            with zipfile.ZipFile(bag) as zf:
                names = set(zf.namelist())
                prefix = "SOLARIUM-BagIt/"
                self.assertIn(prefix + "bagit.txt", names)
                self.assertIn(prefix + "bag-info.txt", names)
                self.assertIn(prefix + "manifest-sha256.txt", names)
                self.assertIn(prefix + "tagmanifest-sha256.txt", names)
                self.assertIn(prefix + "data/index.html", names)
                self.assertIn(prefix + "data/ro-crate-metadata.json", names)
                self.assertIn(prefix + "data/codemeta.json", names)
                self.assertIn(prefix + "data/data/source-health.json", names)
                self.assertIn(prefix + "data/data/software-heritage.json", names)
                self.assertEqual(
                    zf.read(prefix + "data/data/deployment.json"),
                    canonical_bytes(ROOT / "data/deployment.json"),
                )
                self.assertFalse(any("/.git/" in name or "/dist/" in name or "/node_modules/" in name or "/.venv/" in name for name in names))

                bagit = zf.read(prefix + "bagit.txt").decode("utf-8")
                self.assertEqual(
                    bagit,
                    "BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n",
                )
                bag_info = zf.read(prefix + "bag-info.txt").decode("utf-8")
                self.assertIn("Source-Organization: SOLARIUM independent archive project (operated by DWGX)\n", bag_info)
                self.assertIn(f"External-Identifier: {CURRENT_RELEASE_URL}\n", bag_info)
                self.assertIn(f"Bag-Group-Identifier: SOLARIUM-{CURRENT_TAG}\n", bag_info)
                self._verify_manifest(zf, prefix, "manifest-sha256.txt")
                self._verify_manifest(zf, prefix, "tagmanifest-sha256.txt")
                extracted = output / "bagit-extracted"
                zf.extractall(extracted)

            with warnings.catch_warnings():
                warnings.simplefilter("ignore", DeprecationWarning)
                external_bag = bagit_lib.Bag(str(extracted / "SOLARIUM-BagIt"))
                self.assertTrue(external_bag.is_valid(), "bagit 1.9.0 rejected the generated bag")

            first_source = hashlib.sha256(source.read_bytes()).hexdigest()
            first_bag = hashlib.sha256(bag.read_bytes()).hexdigest()
            subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True)
            self.assertEqual(first_source, hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertEqual(first_bag, hashlib.sha256(bag.read_bytes()).hexdigest())

    def test_public_archive_exposes_current_preservation_and_release_links(self) -> None:
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="ro-crate-metadata.json"', index)
        self.assertIn('href="codemeta.json"', index)
        self.assertIn(CURRENT_RELEASE_URL, index)
        worker = (ROOT / "sw.js").read_text(encoding="utf-8")
        self.assertIn("./ro-crate-metadata.json", worker)
        self.assertIn("./codemeta.json", worker)
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["current_main"]["release_tag"], CURRENT_TAG)
        self.assertEqual(receipt["preservation"]["ro_crate"], "ro-crate-metadata.json")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("RO-Crate", readme)
        self.assertIn("BagIt", readme)
        self.assertIn("CodeMeta", readme)
        self.assertIn("python tools/verify.py", readme)
        provenance = (ROOT / "docs/PROVENANCE.md").read_text(encoding="utf-8")
        self.assertIn("RO-Crate", provenance)
        self.assertIn("BagIt", provenance)
        self.assertIn("Software Heritage", provenance)

    def test_current_review_and_v1_1_release_history_are_consistent(self) -> None:
        review = ROOT / "docs/SELF_REVIEW.md"
        self.assertTrue(review.is_file(), "docs/SELF_REVIEW.md")
        review_text = review.read_text(encoding="utf-8")
        self.assertGreater(len(review_text), 3000)
        for needle in ("审计范围", "已修复", "未解决限制", "错误完成声明", "停止条件", "v1.2.0 全量自审"):
            self.assertIn(needle, review_text)

        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="review"', index)
        self.assertIn('href="docs/SELF_REVIEW.md"', index)
        self.assertIn(CURRENT_RELEASE_URL, index)
        self.assertIn("https://github.com/dwgx/solarium/releases/tag/v1.1.0", index)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["current_main"]["state"], "released_evidence")
        self.assertEqual(receipt["current_main"]["evidence_commit"], EVIDENCE_COMMIT)
        self.assertNotIn(f"v{CURRENT_VERSION} candidate", readme)
        self.assertIn(f"Release: <{CURRENT_RELEASE_URL}>", readme)
        self.assertIn("https://github.com/dwgx/solarium/releases/tag/v1.2.0", readme)
        self.assertIn("released_evidence", readme)
        self.assertIn(EVIDENCE_COMMIT, readme)
        provenance = (ROOT / "docs/PROVENANCE.md").read_text(encoding="utf-8")
        self.assertIn(f"## 13. {CURRENT_TAG} 不可变发布证据", provenance)
        self.assertIn("v1.2.0 仍按其真实历史标记", provenance)

        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn(f"version: {CURRENT_VERSION}", citation)
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8-sig"))
        self.assertEqual(package["version"], CURRENT_VERSION)
        manifest = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["id"], "./")
        self.assertEqual(manifest["version"], CURRENT_VERSION)
        self.assertTrue(any(item["url"] == "./#review" for item in manifest["shortcuts"]))

        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        dataset = graph["./"]
        self.assertEqual(dataset["version"], CURRENT_VERSION)
        self.assertIn("./docs/SELF_REVIEW.md", {item["@id"] for item in dataset["hasPart"]})
        self.assertEqual(graph["./docs/SELF_REVIEW.md"]["@type"], "File")
        distribution_ids = {item["@id"] for item in dataset["distribution"]}
        expected_distribution_base = f"https://github.com/dwgx/solarium/releases/download/{CURRENT_TAG}/"
        self.assertEqual(
            distribution_ids,
            {
                expected_distribution_base + "SOLARIUM-Archive-Source.zip",
                expected_distribution_base + "SOLARIUM-BagIt.zip",
                expected_distribution_base + "SHA256SUMS.txt",
            },
        )

        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["schema"], 4)
        current = receipt["current_main"]
        self.assertEqual(current["version"], CURRENT_VERSION)
        self.assertIn(current["state"], {"candidate", "released_observed", "released_evidence"})
        historical = receipt["releases"]["v1.1.0"]
        self.assertEqual(historical["status"], "released")
        self.assertEqual(historical["release_commit"], "ebd29a4f48193b8438c8f5da02aeb770f20575ee")
        self.assertEqual(historical["release_url"], "https://github.com/dwgx/solarium/releases/tag/v1.1.0")
        workflows = historical["workflows"]
        self.assertEqual(workflows["main_verify"]["id"], 46592854625)
        self.assertEqual(workflows["pages"]["id"], 46592852671)
        self.assertEqual(workflows["main_verify"]["conclusion"], "success")
        self.assertEqual(workflows["pages"]["conclusion"], "success")
        assets = {item["name"]: item for item in historical["assets"]}
        self.assertEqual(assets["SOLARIUM-Archive-Source.zip"]["sha256"], "2d19885e71d6c3b691aaedd8778aa5d878eba3e5ed6eab4a74a09a2b299958fa")
        self.assertEqual(assets["SOLARIUM-BagIt.zip"]["sha256"], "68b0f3342ab810d6a7a91db53635fe30242752d23e8ed561bb7ef96ea862354d")
        self.assertEqual(assets["SHA256SUMS.txt"]["sha256"], "16f0e9b181316ba4a53dbaded0042030c8492cb13f69e0209ded1baf9e9ba924")
        self.assertTrue(all(item["public_download_verified"] for item in assets.values()))
        public = historical["public_pages"]
        self.assertTrue(public["exact_file_matches"])
        self.assertFalse(public["mobile"]["overflow"])
        self.assertEqual(public["mobile"]["normal_console_errors"], [])
        self.assertEqual(public["desktop"]["normal_console_errors"], [])
        self.assertEqual(public["mobile"]["axe_blocking"], [])
        self.assertEqual(public["desktop"]["axe_blocking"], [])
        self.assertTrue(public["offline"]["home_reload"] and public["offline"]["self_review_visible"])
        self.assertEqual(public["deep_404"]["home_href"], "/solarium/")
        self.assertIn("最终远端验证", review_text)
        self.assertIn("docs/SELF_REVIEW.md", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn("./docs/SELF_REVIEW.md", (ROOT / "sw.js").read_text(encoding="utf-8"))

    @staticmethod
    def _verify_manifest(zf: zipfile.ZipFile, prefix: str, manifest_name: str) -> None:
        content = zf.read(prefix + manifest_name).decode("utf-8")
        for line in content.splitlines():
            digest, relative = line.split("  ", 1)
            data = zf.read(prefix + relative)
            assert hashlib.sha256(data).hexdigest() == digest, relative


if __name__ == "__main__":
    unittest.main()
