from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ArtifactIntegrityTests(unittest.TestCase):
    def test_manifest_hashes_match_files(self) -> None:
        manifest = json.loads((ROOT / "data/artifacts.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(manifest["artifacts"]), 4)
        for item in manifest["artifacts"]:
            path = ROOT / item["path"]
            self.assertTrue(path.is_file(), item["path"])
            data = path.read_bytes()
            self.assertEqual(len(data), item["bytes"], item["path"])
            self.assertEqual(hashlib.sha256(data).hexdigest(), item["sha256"], item["path"])

    def test_deployment_receipt_and_homepage_link(self) -> None:
        receipt_path = ROOT / "data/deployment.json"
        self.assertTrue(receipt_path.is_file(), "data/deployment.json")
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        self.assertEqual(receipt["pages_url"], "https://dwgx.github.io/solarium/")
        self.assertEqual(
            receipt["initial_deployment"]["commit"],
            "0650b090cce062b8f3b882f57f244d8c2f1031f0",
        )
        self.assertEqual(receipt["initial_deployment"]["workflow_id"], 46576105772)
        self.assertEqual(receipt["initial_deployment"]["workflow_conclusion"], "success")
        self.assertTrue(all(item["pass"] for item in receipt["artifact_integrity"]))
        self.assertFalse(receipt["mobile_verification"]["overflow"])
        self.assertEqual(receipt["migration_regression"]["status"], "resolved")
        homepage = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="data/deployment.json"', homepage)

    def test_public_files_contain_no_private_chat_url_or_credentials(self) -> None:
        forbidden = [
            re.compile(rb"https://chatgpt\.com/c/"),
            re.compile(rb"https://chat\.openai\.com/c/"),
            re.compile(rb"sk-[A-Za-z0-9_-]{16,}"),
            re.compile(rb"gh[opusr]_[A-Za-z0-9]{16,}"),
        ]
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.parts or path.suffix.lower() in {".zip", ".png", ".jpg", ".jpeg", ".webp"}:
                continue
            data = path.read_bytes()
            for pattern in forbidden:
                self.assertIsNone(pattern.search(data), f"{pattern.pattern!r} found in {path}")

    def test_archival_documents_are_substantive(self) -> None:
        requirements = {
            "docs/NIGHT_LETTERS.md": ["反思性写作", "没有后台进程"],
            "docs/UNFINISHED_QUESTIONS.md": ["实验草案", "停止条件"],
            "docs/PLUGIN_WISHLIST.md": ["事务式发布器", "反滥用"],
            "docs/PROVENANCE.md": ["公开边界", "SHA-256"],
            "docs/CORRECTIONS.md": ["404", "错误完成声明"],
            "README.md": ["https://dwgx.github.io/solarium/", "离线"],
            "NOTICE.md": ["not an OpenAI website", "DWGX"],
            "CITATION.cff": ["cff-version", "SOLARIUM"],
        }
        for relative, needles in requirements.items():
            text = (ROOT / relative).read_text(encoding="utf-8")
            self.assertGreater(len(text), 300, relative)
            for needle in needles:
                self.assertIn(needle, text, f"{needle!r} absent from {relative}")


if __name__ == "__main__":
    unittest.main()
