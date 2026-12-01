from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools import release_evidence

ROOT = Path(__file__).resolve().parents[1]
HEX_A = "a" * 40
HEX_B = "b" * 40
HEX_C = "c" * 40
HEX_D = "d" * 64
HEX_E = "e" * 64
HEX_F = "f" * 64
TEST_VERSION = "1.2.1"
TEST_TAG = f"v{TEST_VERSION}"


def candidate_root(tmp: str) -> Path:
    root = Path(tmp)
    (root / "data").mkdir()
    receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
    current = receipt["current_main"]
    current.update(
        {
            "version": TEST_VERSION,
            "state": "candidate",
            "working_branch": "audit/immutable-release-v1.2.1",
            "release_tag": TEST_TAG,
            "observed_commit": None,
            "evidence_commit": None,
        }
    )
    release = copy.deepcopy(receipt["releases"]["v1.2.0"])
    release.update(
        {
            "version": TEST_VERSION,
            "status": "candidate",
            "release_commit": None,
            "evidence_commit": None,
            "release_url": f"https://github.com/dwgx/solarium/releases/tag/{TEST_TAG}",
            "published_at": None,
            "pull_request": None,
            "workflows": {},
            "assets": [],
            "public_pages": {},
            "software_heritage_follow_up": None,
            "required_integrity": {"immutable_release": True, "release_attestation": True},
            "github_release": {
                "release_id": None,
                "immutable": None,
                "attestation_verified": None,
                "attested_tag": None,
                "attested_commit": None,
                "attested_assets": [],
                "api_version": "2026-03-10",
                "observed_at": None,
            },
        }
    )
    receipt["releases"][TEST_TAG] = release
    receipt_bytes = release_evidence._json_bytes(receipt)
    (root / "data/deployment.json").write_bytes(receipt_bytes)

    crate = json.loads((ROOT / "ro-crate-metadata.json").read_text(encoding="utf-8"))
    extra = []
    for entity in crate["@graph"]:
        identifier = entity.get("@id", "")
        if identifier == "./data/deployment.json":
            entity["contentSize"] = str(len(receipt_bytes))
        if "/releases/download/v1.2.0/" in identifier:
            clone = copy.deepcopy(entity)
            clone["@id"] = identifier.replace("/v1.2.0/", f"/{TEST_TAG}/")
            clone.pop("identifier", None)
            clone.pop("contentSize", None)
            clone.pop("datePublished", None)
            clone["creativeWorkStatus"] = "candidate"
            clone["description"] = (
                f"Candidate distribution for {TEST_TAG}; digest and size remain unknown "
                "until the public release is independently downloaded."
            )
            extra.append(clone)
    crate["@graph"].extend(extra)
    (root / "ro-crate-metadata.json").write_bytes(
        release_evidence._json_bytes(crate, sort_keys=True)
    )
    return root


def observation() -> dict:
    return {
        "schema": 2,
        "version": TEST_VERSION,
        "tag": TEST_TAG,
        "release_commit": HEX_A,
        "published_at": "2026-12-02T03:00:00Z",
        "release_url": f"https://github.com/dwgx/solarium/releases/tag/{TEST_TAG}",
        "pull_request": {
            "number": 4,
            "url": "https://github.com/dwgx/solarium/pull/4",
            "base_commit": HEX_B,
            "head_commit": HEX_C,
            "merge_commit": HEX_A,
            "merged_at": "2026-12-02T02:40:00Z",
        },
        "workflows": {
            "pr_verify": {
                "id": 1001,
                "head_sha": HEX_C,
                "conclusion": "success",
                "url": "https://github.com/dwgx/solarium/actions/runs/1001",
            },
            "main_verify": {
                "id": 1002,
                "head_sha": HEX_A,
                "conclusion": "success",
                "url": "https://github.com/dwgx/solarium/actions/runs/1002",
            },
            "pages": {
                "id": 1003,
                "head_sha": HEX_A,
                "conclusion": "success",
                "url": "https://github.com/dwgx/solarium/actions/runs/1003",
            },
        },
        "assets": [
            {
                "name": "SOLARIUM-Archive-Source.zip",
                "bytes": 100,
                "sha256": HEX_D,
                "url": f"https://github.com/dwgx/solarium/releases/download/{TEST_TAG}/SOLARIUM-Archive-Source.zip",
                "public_download_verified": True,
            },
            {
                "name": "SOLARIUM-BagIt.zip",
                "bytes": 200,
                "sha256": HEX_E,
                "url": f"https://github.com/dwgx/solarium/releases/download/{TEST_TAG}/SOLARIUM-BagIt.zip",
                "public_download_verified": True,
            },
            {
                "name": "SHA256SUMS.txt",
                "bytes": 179,
                "sha256": HEX_F,
                "url": f"https://github.com/dwgx/solarium/releases/download/{TEST_TAG}/SHA256SUMS.txt",
                "public_download_verified": True,
            },
        ],
        "github_release": {
            "release_id": 3001,
            "immutable": True,
            "attestation_verified": True,
            "attested_tag": TEST_TAG,
            "attested_commit": HEX_A,
            "attested_assets": [
                {"name": "SOLARIUM-Archive-Source.zip", "digest": "sha256:" + HEX_D},
                {"name": "SOLARIUM-BagIt.zip", "digest": "sha256:" + HEX_E},
                {"name": "SHA256SUMS.txt", "digest": "sha256:" + HEX_F},
            ],
            "api_version": "2026-03-10",
            "observed_at": "2026-12-02T03:01:00Z",
        },
        "public_pages": {
            "tested_commit": HEX_A,
            "exact_file_matches": True,
            "mobile": {
                "viewport": {"width": 390, "height": 844},
                "client_width": 390,
                "document_scroll_width": 390,
                "body_scroll_width": 390,
                "overflow": False,
                "normal_console_errors": [],
                "axe_blocking": [],
            },
            "desktop": {
                "viewport": {"width": 1440, "height": 1000},
                "client_width": 1440,
                "document_scroll_width": 1440,
                "body_scroll_width": 1440,
                "overflow": False,
                "normal_console_errors": [],
                "axe_blocking": [],
            },
            "offline": {"home_reload": True, "deep_asset_reload": True},
            "deep_404": {"status": 404, "home_href": "/solarium/"},
            "verified_files": [
                {
                    "path": path,
                    "status": 200,
                    "bytes": index + 1,
                    "sha256": HEX_D,
                    "exact_repo_match": True,
                }
                for index, path in enumerate(sorted(release_evidence.REQUIRED_PUBLIC_FILES))
            ],
        },
        "software_heritage_follow_up": {
            "status": "succeeded",
            "request_id": 2001,
            "snapshot_swhid": "swh:1:snp:" + ("1" * 40),
            "snapshot_url": "https://archive.softwareheritage.org/swh:1:snp:" + ("1" * 40),
            "observed_at": "2026-12-02T03:10:00Z",
        },
    }


class ReleaseEvidenceToolTests(unittest.TestCase):
    def test_candidate_status_reports_unfinished_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = candidate_root(tmp)
            status = release_evidence.release_status(root, TEST_TAG)
            self.assertEqual(status["state"], "candidate")
            self.assertFalse(status["complete"])
            self.assertIn("release_observation", status["missing"])
            self.assertIn("immutable_release", status["missing"])
            self.assertIn("release_attestation", status["missing"])
            self.assertIn("sealed_evidence_commit", status["missing"])

    def test_pr_workflow_requires_a_real_run_id_and_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = candidate_root(tmp)
            for key, value in (("id", 0), ("url", "not-a-run-url")):
                bad = observation()
                bad["workflows"]["pr_verify"][key] = value
                with self.assertRaisesRegex(ValueError, "pr_verify workflow"):
                    release_evidence.apply_observation(root, bad)

    def test_mutable_or_unattested_release_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = candidate_root(tmp)
            for field in ("immutable", "attestation_verified"):
                bad = observation()
                bad["github_release"][field] = False
                with self.assertRaisesRegex(ValueError, field):
                    release_evidence.apply_observation(root, bad)

    def test_attestation_must_bind_every_asset_digest_and_release_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = candidate_root(tmp)
            bad = observation()
            bad["github_release"]["attested_assets"][0]["digest"] = "sha256:" + HEX_E
            with self.assertRaisesRegex(ValueError, "attested asset"):
                release_evidence.apply_observation(root, bad)
            bad = observation()
            bad["github_release"]["attested_commit"] = HEX_B
            with self.assertRaisesRegex(ValueError, "attested_commit"):
                release_evidence.apply_observation(root, bad)

    def test_pending_software_heritage_request_is_accepted_and_recorded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = candidate_root(tmp)
            pending = observation()
            pending["software_heritage_follow_up"] = {
                "status": "pending",
                "request_id": 2713091,
                "request_url": "https://archive.softwareheritage.org/api/1/origin/save/2713091/",
                "save_request_status": "accepted",
                "save_task_status": "scheduled",
                "snapshot_swhid": None,
                "snapshot_url": None,
                "observed_at": "2026-12-02T02:46:20+09:00",
            }
            result = release_evidence.apply_observation(root, pending)
            self.assertTrue(result["changed"])
            receipt = json.loads((root / "data/deployment.json").read_text(encoding="utf-8"))
            release = receipt["releases"][TEST_TAG]
            self.assertEqual(release["software_heritage_follow_up"]["status"], "pending")
            self.assertEqual(receipt["preservation"]["software_heritage_status"], "pending")
            self.assertEqual(receipt["preservation"]["software_heritage_request_id"], 2713091)
            self.assertIsNone(receipt["preservation"]["software_heritage_snapshot_swhid"])

    def test_pending_software_heritage_request_rejects_invented_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = candidate_root(tmp)
            pending = observation()
            pending["software_heritage_follow_up"] = {
                "status": "pending",
                "request_id": 2713091,
                "request_url": "https://archive.softwareheritage.org/api/1/origin/save/2713091/",
                "save_request_status": "accepted",
                "save_task_status": "scheduled",
                "snapshot_swhid": "swh:1:snp:" + ("1" * 40),
                "snapshot_url": "https://archive.softwareheritage.org/swh:1:snp:" + ("1" * 40),
                "observed_at": "2026-12-02T02:46:20+09:00",
            }
            with self.assertRaisesRegex(ValueError, "pending.*snapshot"):
                release_evidence.apply_observation(root, pending)

    def test_invalid_observation_is_rejected_without_partial_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = candidate_root(tmp)
            before_receipt = (root / "data/deployment.json").read_bytes()
            before_crate = (root / "ro-crate-metadata.json").read_bytes()
            bad = observation()
            bad["workflows"]["pages"]["conclusion"] = "failure"
            with self.assertRaisesRegex(ValueError, "pages.*success"):
                release_evidence.apply_observation(root, bad)
            self.assertEqual((root / "data/deployment.json").read_bytes(), before_receipt)
            self.assertEqual((root / "ro-crate-metadata.json").read_bytes(), before_crate)

    def test_apply_is_atomic_and_idempotent_then_seal_records_prior_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = candidate_root(tmp)
            result = release_evidence.apply_observation(root, observation())
            self.assertTrue(result["changed"])
            self.assertEqual(result["state"], "released_observed")

            receipt = json.loads((root / "data/deployment.json").read_text(encoding="utf-8"))
            release = receipt["releases"][TEST_TAG]
            self.assertEqual(release["status"], "released")
            self.assertEqual(release["release_commit"], HEX_A)
            self.assertIsNone(release["evidence_commit"])
            self.assertTrue(release["github_release"]["immutable"])
            self.assertTrue(release["github_release"]["attestation_verified"])
            self.assertEqual(release["github_release"]["attested_commit"], HEX_A)
            self.assertEqual(receipt["current_main"]["state"], "released_observed")
            self.assertEqual(receipt["current_main"]["working_branch"], "main")
            self.assertEqual(receipt["current_main"]["observed_commit"], HEX_A)
            self.assertIn(HEX_A, receipt["current_main"]["note"])
            self.assertIn("independently observed", receipt["current_main"]["note"])
            self.assertNotIn("Candidate metadata", receipt["current_main"]["note"])
            self.assertIn("sealing is still pending", receipt["current_main"]["note"])
            self.assertEqual(receipt["preservation"]["software_heritage_request_id"], 2001)

            crate = json.loads((root / "ro-crate-metadata.json").read_text(encoding="utf-8"))
            graph = {item["@id"]: item for item in crate["@graph"]}
            source_url = f"https://github.com/dwgx/solarium/releases/download/{TEST_TAG}/SOLARIUM-Archive-Source.zip"
            self.assertEqual(graph[source_url]["identifier"], "sha256:" + HEX_D)
            self.assertEqual(graph[source_url]["contentSize"], "100")
            self.assertEqual(graph[source_url]["creativeWorkStatus"], "released")

            second = release_evidence.apply_observation(root, copy.deepcopy(observation()))
            self.assertFalse(second["changed"])

            sealed = release_evidence.seal_evidence(root, HEX_B)
            self.assertTrue(sealed["changed"])
            self.assertEqual(sealed["state"], "released_evidence")
            receipt = json.loads((root / "data/deployment.json").read_text(encoding="utf-8"))
            self.assertEqual(receipt["current_main"]["evidence_commit"], HEX_B)
            self.assertEqual(receipt["releases"][TEST_TAG]["evidence_commit"], HEX_B)
            self.assertIn(HEX_B, receipt["current_main"]["note"])
            self.assertFalse(release_evidence.seal_evidence(root, HEX_B)["changed"])
            self.assertTrue(release_evidence.release_status(root, TEST_TAG)["complete"])

    def test_conflicting_replay_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = candidate_root(tmp)
            release_evidence.apply_observation(root, observation())
            conflict = observation()
            conflict["release_commit"] = HEX_B
            conflict["github_release"]["attested_commit"] = HEX_B
            conflict["pull_request"]["merge_commit"] = HEX_B
            conflict["workflows"]["main_verify"]["head_sha"] = HEX_B
            conflict["workflows"]["pages"]["head_sha"] = HEX_B
            conflict["public_pages"]["tested_commit"] = HEX_B
            with self.assertRaisesRegex(ValueError, "conflicting release observation"):
                release_evidence.apply_observation(root, conflict)


class CheckedInReleaseEvidenceTests(unittest.TestCase):
    def test_v1_2_checked_in_evidence_is_sealed_and_documented(self) -> None:
        receipt = json.loads((ROOT / "data/deployment.json").read_text(encoding="utf-8"))
        release = receipt["releases"]["v1.2.0"]
        expected = "626029b38e8cb25c354cd0383042f18c59a50c04"
        self.assertEqual(release["status"], "released")
        self.assertEqual(release["release_commit"], "7279f379deae2759cdb91b02bc5b9490586bbf5e")
        self.assertEqual(release["evidence_commit"], expected)
        self.assertTrue(release_evidence.release_status(ROOT, "v1.2.0")["complete"])
        review = (ROOT / "docs/SELF_REVIEW.md").read_text(encoding="utf-8")
        self.assertIn("## 11. v1.2.0 全量自审", review)
        self.assertIn(expected, review)


if __name__ == "__main__":
    unittest.main()
