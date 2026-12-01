from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PERMANENT_EXCEPTIONS = {
    "ro-crate-1.3_89.0": "SOLARIUM is not a registered research organization, so a ROR must not be fabricated.",
    "ro-crate-1.3_91.0": "No ORCID has been supplied by DWGX, so an ORCID must not be guessed.",
}
CANDIDATE_AVAILABILITY_CHECK = "ro-crate-1.3_75.1"
SUPPORTED_STATES = {"candidate", "released_observed", "released_evidence"}


def validation_plan(state: str, tag: str | None = None) -> dict[str, Any]:
    if state not in SUPPORTED_STATES:
        raise ValueError(f"unsupported release state: {state}")
    exceptions = dict(PERMANENT_EXCEPTIONS)
    if state == "candidate":
        release_label = tag or "current candidate release"
        exceptions[CANDIDATE_AVAILABILITY_CHECK] = (
            f"The {release_label} distribution URLs do not exist until the public release "
            "is created; release evidence verifies them afterward."
        )
    skips = sorted(exceptions)
    command = [
        "rocrate-validator",
        "--no-interactive",
        "--disable-color",
        "validate",
        ".",
        "--requirement-severity",
        "recommended",
        "--skip-checks",
        ",".join(skips),
    ]
    return {"state": state, "explicit_skips": skips, "reasons": exceptions, "command": command}


def current_release(root: Path) -> tuple[str, str]:
    receipt = json.loads((Path(root) / "data" / "deployment.json").read_text(encoding="utf-8"))
    current = receipt.get("current_main", {})
    state = current.get("state")
    tag = current.get("release_tag")
    if not isinstance(state, str):
        raise ValueError("deployment receipt is missing current_main.state")
    if not isinstance(tag, str) or not tag:
        raise ValueError("deployment receipt is missing current_main.release_tag")
    return state, tag


def current_state(root: Path) -> str:
    return current_release(root)[0]


def _resolve_validator(env: dict[str, str]) -> str:
    resolved = shutil.which("rocrate-validator", path=env.get("PATH"))
    if not resolved:
        raise FileNotFoundError("rocrate-validator is not available on PATH")
    return resolved


def run_validation(root: Path = ROOT, state: str | None = None) -> dict[str, Any]:
    root = Path(root).resolve()
    receipt_state, receipt_tag = current_release(root)
    selected_state = state or receipt_state
    plan = validation_plan(selected_state, receipt_tag)
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    with tempfile.TemporaryDirectory(prefix="solarium-rocrate-") as tmp:
        report_path = Path(tmp) / "report.json"
        command = [
            _resolve_validator(env),
            *plan["command"][1:],
            "--output-format",
            "json",
            "--output-file",
            str(report_path),
        ]
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
        if not report_path.is_file():
            raise RuntimeError(
                "RO-Crate validator did not produce a report\n"
                + result.stdout
                + result.stderr
            )
        report = json.loads(report_path.read_text(encoding="utf-8"))
    skipped = {item["identifier"] for item in report.get("skipped_check_details", [])}
    missing_explicit = set(plan["explicit_skips"]) - skipped
    if missing_explicit:
        raise RuntimeError(f"validator did not record configured skips: {sorted(missing_explicit)}")
    if result.returncode != 0 or report.get("passed") is not True or report.get("issues"):
        issues = [
            {
                "check": item.get("check", {}).get("identifier"),
                "severity": item.get("severity"),
                "message": item.get("message"),
                "entity": item.get("violatingEntity"),
            }
            for item in report.get("issues", [])
        ]
        raise RuntimeError(
            json.dumps(
                {
                    "returncode": result.returncode,
                    "passed": report.get("passed"),
                    "issues": issues,
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    statistics = report.get("statistics", {})
    return {
        "state": selected_state,
        "profile": "ro-crate-1.3",
        "passed": True,
        "passed_checks": statistics.get("total_passed_checks"),
        "failed_checks": statistics.get("total_failed_checks"),
        "skipped_checks": statistics.get("total_skipped_checks"),
        "explicit_skips": plan["explicit_skips"],
        "reasons": plan["reasons"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate SOLARIUM RO-Crate 1.3 metadata with state-aware exceptions.")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--state", choices=sorted(SUPPORTED_STATES))
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args(argv)
    receipt_state, receipt_tag = current_release(args.root)
    selected_state = args.state or receipt_state
    if args.plan:
        output = validation_plan(selected_state, receipt_tag)
    else:
        output = run_validation(args.root, selected_state)
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
