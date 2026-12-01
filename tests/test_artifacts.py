from __future__ import annotations

import hashlib
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]


class LocalReferenceParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.references: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        for key in ("href", "src"):
            value = data.get(key)
            if value:
                self.references.append(value)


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
        self.assertEqual(receipt["schema"], 4)
        self.assertEqual(receipt["archive_identity"]["pages_url"], "https://dwgx.github.io/solarium/")
        initial = receipt["history"]["initial_deployment"]
        self.assertEqual(
            initial["commit"],
            "0650b090cce062b8f3b882f57f244d8c2f1031f0",
        )
        self.assertEqual(initial["workflow_id"], 46576105772)
        self.assertEqual(initial["workflow_conclusion"], "success")
        self.assertTrue(all(item["pass"] for item in receipt["immutable_artifacts"]))
        self.assertFalse(receipt["history"]["initial_mobile_verification"]["overflow"])
        self.assertEqual(receipt["history"]["first_false_completion_incident"]["status"], "resolved")
        homepage = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="data/deployment.json"', homepage)

    def test_all_public_html_local_references_resolve(self) -> None:
        missing: list[str] = []
        ignored_parts = {".git", ".venv", "node_modules", "dist", "downloads", "__pycache__"}
        for html_path in ROOT.rglob("*.html"):
            if ignored_parts.intersection(html_path.parts):
                continue
            parser = LocalReferenceParser()
            parser.feed(html_path.read_text(encoding="utf-8"))
            for reference in parser.references:
                if reference.startswith(("#", "mailto:", "data:", "javascript:")):
                    continue
                parsed = urlparse(reference)
                if parsed.scheme in {"http", "https"} or not parsed.path:
                    continue
                relative = unquote(parsed.path)
                if relative.startswith("/solarium/"):
                    target = ROOT / relative.removeprefix("/solarium/")
                elif relative.startswith("/"):
                    target = ROOT / relative.lstrip("/")
                else:
                    target = html_path.parent / relative
                target = target.resolve()
                if target.suffix.lower() == ".md" and parsed.fragment:
                    missing.append(f"{html_path.relative_to(ROOT).as_posix()} -> {reference} (raw Markdown has no HTML anchor)")
                elif not target.exists():
                    missing.append(f"{html_path.relative_to(ROOT).as_posix()} -> {reference}")
        self.assertEqual(missing, [])

    def test_observatory_compatibility_documents_match_canonical_sources(self) -> None:
        pairs = {
            "artifacts/docs/research_report.md": "collections/model-behavior-observatory/docs/research_report.md",
            "artifacts/docs/rubric.md": "collections/model-behavior-observatory/docs/rubric.md",
        }
        worker = (ROOT / "sw.js").read_text(encoding="utf-8")
        for compatibility, canonical in pairs.items():
            self.assertTrue((ROOT / compatibility).is_file(), compatibility)
            self.assertEqual((ROOT / compatibility).read_bytes(), (ROOT / canonical).read_bytes())
            self.assertIn(f"./{compatibility}", worker)

    def test_public_files_contain_no_private_chat_url_or_credentials(self) -> None:
        forbidden = [
            re.compile(rb"https://chatgpt\.com/c/"),
            re.compile(rb"https://chat\.openai\.com/c/"),
            re.compile(rb"sk-[A-Za-z0-9_-]{16,}"),
            re.compile(rb"gh[opusr]_[A-Za-z0-9]{16,}"),
        ]
        ignored_parts = {".git", ".venv", "node_modules", "dist", "downloads", "__pycache__"}
        for path in ROOT.rglob("*"):
            if (
                not path.is_file()
                or ignored_parts.intersection(path.parts)
                or path.suffix.lower() in {".zip", ".png", ".jpg", ".jpeg", ".webp"}
            ):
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
            "docs/SELF_REVIEW.md": ["审计范围", "未解决限制", "停止条件"],
            "docs/RELEASE_PROCESS.md": ["released_observed", "released_evidence", "不自指"],
            "README.md": ["https://dwgx.github.io/solarium/", "离线", "docs/RELEASE_PROCESS.md"],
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
