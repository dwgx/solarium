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

ROOT = Path(__file__).resolve().parents[1]


class PreservationMetadataTests(unittest.TestCase):
    def test_ro_crate_describes_archive_and_contributors(self) -> None:
        path = ROOT / "ro-crate-metadata.json"
        self.assertTrue(path.is_file(), "ro-crate-metadata.json")
        crate = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(crate["@context"], "https://w3id.org/ro/crate/1.1/context")
        graph = {item["@id"]: item for item in crate["@graph"]}
        metadata = graph["ro-crate-metadata.json"]
        self.assertEqual(metadata["about"]["@id"], "./")
        self.assertEqual(metadata["conformsTo"]["@id"], "https://w3id.org/ro/crate/1.1")
        dataset = graph["./"]
        self.assertIn("Dataset", dataset["@type"])
        self.assertEqual(dataset["version"], "1.1.0")
        self.assertEqual(dataset["creator"]["@id"], "#dwgx")
        self.assertEqual(dataset["contributor"]["@id"], "#gpt-5-6-sol-session")
        distributions = {item["@id"] for item in dataset["distribution"]}
        self.assertEqual(distributions, {"#source-release", "#bagit-release", "#checksums-release"})
        self.assertEqual(graph["#source-release"]["identifier"], "sha256:2d19885e71d6c3b691aaedd8778aa5d878eba3e5ed6eab4a74a09a2b299958fa")
        self.assertEqual(graph["#source-release"]["contentSize"], "882353")
        self.assertEqual(graph["#bagit-release"]["identifier"], "sha256:68b0f3342ab810d6a7a91db53635fe30242752d23e8ed561bb7ef96ea862354d")
        self.assertEqual(graph["#bagit-release"]["contentSize"], "893316")
        self.assertEqual(graph["#checksums-release"]["identifier"], "sha256:16f0e9b181316ba4a53dbaded0042030c8492cb13f69e0209ded1baf9e9ba924")
        self.assertEqual(graph["#checksums-release"]["contentSize"], "179")
        self.assertEqual(
            graph["#bagit-release"]["conformsTo"]["@id"],
            "https://www.rfc-editor.org/rfc/rfc8493",
        )
        parts = {item["@id"] for item in dataset["hasPart"]}
        self.assertTrue({
            "artifacts/finite-light.html",
            "artifacts/model-behavior-observatory.html",
            "data/artifacts.json",
            "data/deployment.json",
            "docs/CORRECTIONS.md",
            "docs/PLUGIN_WISHLIST.md",
        }.issubset(parts))
        self.assertEqual(graph["#dwgx"]["@type"], "Person")
        self.assertIn("not repository owner", graph["#gpt-5-6-sol-session"]["description"])

    def test_citation_and_ro_crate_use_valid_compacted_metadata(self) -> None:
        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertNotIn('given-names: ""', citation)
        self.assertIn('name: "GPT-5.6 Sol session"', citation)

        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        root = graph["./"]
        self.assertEqual(root["author"]["@id"], "#dwgx")
        self.assertEqual(root["publisher"]["@id"], "#solarium-project")
        self.assertEqual(graph["#solarium-project"]["@type"], "Organization")
        self.assertEqual(graph["#solarium-project"]["url"]["@id"], "https://dwgx.github.io/solarium/")
        self.assertIn("not a separate legal entity", graph["#solarium-project"]["description"])
        self.assertEqual(graph["#dwgx"]["affiliation"]["@id"], "#solarium-project")
        self.assertIsInstance(root["conformsTo"], dict)
        self.assertEqual(root["conformsTo"]["@id"], "https://w3id.org/ro/crate/1.1")

        for item in crate["@graph"]:
            self.assertNotIn("sha256", item, item.get("@id"))
        for artifact_id in (
            "artifacts/finite-light.html",
            "artifacts/model-behavior-observatory.html",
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

            with zipfile.ZipFile(bag) as zf:
                names = set(zf.namelist())
                prefix = "SOLARIUM-BagIt/"
                self.assertIn(prefix + "bagit.txt", names)
                self.assertIn(prefix + "bag-info.txt", names)
                self.assertIn(prefix + "manifest-sha256.txt", names)
                self.assertIn(prefix + "tagmanifest-sha256.txt", names)
                self.assertIn(prefix + "data/index.html", names)
                self.assertIn(prefix + "data/ro-crate-metadata.json", names)
                self.assertFalse(any("/.git/" in name or "/dist/" in name or "/node_modules/" in name for name in names))

                bagit = zf.read(prefix + "bagit.txt").decode("utf-8")
                self.assertEqual(
                    bagit,
                    "BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n",
                )
                bag_info = zf.read(prefix + "bag-info.txt").decode("utf-8")
                self.assertIn("Source-Organization: SOLARIUM independent archive project (operated by DWGX)\n", bag_info)
                self.assertIn("External-Identifier: https://github.com/dwgx/solarium/releases/tag/v1.1.0\n", bag_info)
                self.assertIn("Bag-Group-Identifier: SOLARIUM-v1.1.0\n", bag_info)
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

    def test_public_archive_exposes_preservation_and_release_links(self) -> None:
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="ro-crate-metadata.json"', index)
        self.assertIn("https://github.com/dwgx/solarium/releases/tag/v1.1.0", index)
        worker = (ROOT / "sw.js").read_text(encoding="utf-8")
        self.assertIn("./ro-crate-metadata.json", worker)
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["preservation"]["release_version"], "v1.1.0")
        self.assertEqual(receipt["preservation"]["ro_crate"], "ro-crate-metadata.json")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("RO-Crate", readme)
        self.assertIn("BagIt", readme)
        self.assertIn("python -m unittest discover -s tests -v", readme)
        provenance = (ROOT / "docs/PROVENANCE.md").read_text(encoding="utf-8")
        self.assertIn("RO-Crate", provenance)
        self.assertIn("BagIt", provenance)

    def test_self_review_and_v1_1_release_surface_are_consistent(self) -> None:
        review = ROOT / "docs/SELF_REVIEW.md"
        self.assertTrue(review.is_file(), "docs/SELF_REVIEW.md")
        review_text = review.read_text(encoding="utf-8")
        self.assertGreater(len(review_text), 3000)
        for needle in ("审计范围", "已修复", "未解决限制", "错误完成声明", "停止条件"):
            self.assertIn(needle, review_text)

        release_url = "https://github.com/dwgx/solarium/releases/tag/v1.1.0"
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="review"', index)
        self.assertIn('href="docs/SELF_REVIEW.md"', index)
        self.assertIn(release_url, index)
        self.assertNotIn("https://github.com/dwgx/solarium/releases/tag/v1.0.0", index)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("GitHub Releases v1.1.0", readme)
        provenance = (ROOT / "docs/PROVENANCE.md").read_text(encoding="utf-8")
        self.assertIn("GitHub Release `v1.1.0`", provenance)

        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn("version: 1.1.0", citation)
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(package["version"], "1.1.0")
        manifest = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["id"], "./")
        self.assertTrue(any(item["url"] == "./#review" for item in manifest["shortcuts"]))

        crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
        graph = {item["@id"]: item for item in crate["@graph"]}
        dataset = graph["./"]
        self.assertEqual(dataset["version"], "1.1.0")
        self.assertIn("docs/SELF_REVIEW.md", {item["@id"] for item in dataset["hasPart"]})
        self.assertEqual(graph["docs/SELF_REVIEW.md"]["@type"], "CreativeWork")
        self.assertIn("/v1.1.0/", graph["#source-release"]["contentUrl"]["@id"] )
        self.assertIn("/v1.1.0/", graph["#bagit-release"]["contentUrl"]["@id"] )

        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["schema"], 2)
        self.assertEqual(receipt["self_review"]["version"], "1.1.0")
        self.assertEqual(receipt["self_review"]["status"], "released")
        self.assertEqual(receipt["self_review"]["release_commit"], "ebd29a4f48193b8438c8f5da02aeb770f20575ee")
        self.assertEqual(receipt["preservation"]["release_url"], release_url)
        workflows = receipt["v1_1_release"]["workflows"]
        self.assertEqual(workflows["main_verify"]["id"], 46592854625)
        self.assertEqual(workflows["pages"]["id"], 46592852671)
        self.assertEqual(workflows["main_verify"]["conclusion"], "success")
        self.assertEqual(workflows["pages"]["conclusion"], "success")
        release = receipt["v1_1_release"]["release"]
        self.assertEqual(release["tag"], "v1.1.0")
        self.assertEqual(release["target_commit"], "ebd29a4f48193b8438c8f5da02aeb770f20575ee")
        assets = {item["name"]: item for item in release["assets"]}
        self.assertEqual(assets["SOLARIUM-Archive-Source.zip"]["sha256"], "2d19885e71d6c3b691aaedd8778aa5d878eba3e5ed6eab4a74a09a2b299958fa")
        self.assertEqual(assets["SOLARIUM-BagIt.zip"]["sha256"], "68b0f3342ab810d6a7a91db53635fe30242752d23e8ed561bb7ef96ea862354d")
        self.assertEqual(assets["SHA256SUMS.txt"]["sha256"], "16f0e9b181316ba4a53dbaded0042030c8492cb13f69e0209ded1baf9e9ba924")
        self.assertTrue(all(item["public_download_verified"] for item in assets.values()))
        public = receipt["v1_1_release"]["public_pages"]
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
