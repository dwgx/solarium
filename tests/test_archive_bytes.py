from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.archive_bytes import canonical_bytes, canonical_size, stable_path_key


class CanonicalArchiveBytesTests(unittest.TestCase):
    def test_text_line_endings_are_normalized_to_lf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metadata.json"
            path.write_bytes(b'{\r\n  "value": 1\r\n}\r\n')
            self.assertEqual(canonical_bytes(path), b'{\n  "value": 1\n}\n')
            self.assertEqual(canonical_size(path), 17)

    def test_binary_payload_is_preserved_byte_for_byte(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "image.png"
            payload = b"\x89PNG\r\n\x1a\n\x00binary\r\n"
            path.write_bytes(payload)
            self.assertEqual(canonical_bytes(path), payload)
            self.assertEqual(canonical_size(path), len(payload))

    def test_case_insensitive_posix_order_is_platform_independent(self) -> None:
        names = [
            "collections/demo/app.js",
            "collections/demo/README.md",
            "collections/demo/Assets/z.png",
            "collections/demo/assets/A.png",
        ]
        self.assertEqual(
            sorted(names, key=stable_path_key),
            [
                "collections/demo/app.js",
                "collections/demo/assets/A.png",
                "collections/demo/Assets/z.png",
                "collections/demo/README.md",
            ],
        )

    def test_nul_containing_unknown_file_is_treated_as_binary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "payload.dat"
            payload = b"left\r\n\x00right\r\n"
            path.write_bytes(payload)
            self.assertEqual(canonical_bytes(path), payload)


if __name__ == "__main__":
    unittest.main()
