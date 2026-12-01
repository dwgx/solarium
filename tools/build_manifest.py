from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITEMS = [
    ("finite-light", "《GPT-5.6 Sol：有限之光》", "artifacts/finite-light.html"),
    ("observatory", "《模型时代的失物清单》", "artifacts/model-behavior-observatory.html"),
    ("finite-light-source", "有限之光源码说明", "collections/finite-light-source/README.md"),
    ("observatory-research", "行为观测站研究报告", "collections/model-behavior-observatory/docs/research_report.md"),
]


def build(generated: str) -> dict[str, object]:
    artifacts: list[dict[str, object]] = []
    for key, label, relative in ITEMS:
        path = ROOT / relative
        data = path.read_bytes()
        artifacts.append(
            {
                "key": key,
                "label": label,
                "path": relative,
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
    return {"schema": 1, "generated": generated, "artifacts": artifacts}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--generated", default="2026-12-01T00:00:00+09:00")
    args = parser.parse_args()
    payload = build(args.generated)
    output = ROOT / "data/artifacts.json"
    temporary = output.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(output)
    print(output)


if __name__ == "__main__":
    main()
