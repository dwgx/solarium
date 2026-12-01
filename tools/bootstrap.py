from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_VENV = ROOT / ".venv"


def venv_python(venv: Path) -> Path:
    venv = Path(venv).resolve()
    if os.name == "nt":
        return venv / "Scripts" / "python.exe"
    return venv / "bin" / "python"


def build_bootstrap_plan(venv: Path, *, install_browser: bool = True) -> list[list[str]]:
    venv = Path(venv).resolve()
    python = venv_python(venv)
    plan: list[list[str]] = [
        [sys.executable, "-m", "venv", str(venv)],
        [str(python), "-m", "pip", "install", "--upgrade", "pip"],
        [
            str(python),
            "-m",
            "pip",
            "install",
            "-r",
            str(ROOT / "requirements-dev.txt"),
            "-r",
            str(ROOT / "requirements-metadata.txt"),
        ],
        ["npm", "ci"],
    ]
    if install_browser:
        plan.extend(
            [
                [str(python), "-m", "playwright", "install", "chromium"],
                ["npm", "exec", "--", "playwright", "install", "chromium"],
            ]
        )
    return plan


def run(command: list[str]) -> None:
    resolved = resolve_command(command)
    print("+", subprocess.list2cmdline(resolved), flush=True)
    subprocess.run(resolved, cwd=ROOT, check=True)


def resolve_command(command: list[str], env: dict[str, str] | None = None) -> list[str]:
    if not command:
        raise ValueError("command must not be empty")
    executable = command[0]
    candidate = Path(executable)
    if candidate.is_absolute() or candidate.parent != Path("."):
        if not candidate.is_file():
            raise FileNotFoundError(f"executable not found: {candidate}")
        return [str(candidate), *command[1:]]
    resolved = shutil.which(executable, path=(env or os.environ).get("PATH"))
    if not resolved:
        raise FileNotFoundError(f"executable not found on PATH: {executable}")
    return [resolved, *command[1:]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Create an isolated SOLARIUM verification environment without changing global Python packages.",
    )
    parser.add_argument("--venv", type=Path, default=DEFAULT_VENV, help="virtual environment path (default: .venv)")
    parser.add_argument("--skip-browser", action="store_true", help="do not install Playwright Chromium")
    parser.add_argument("--dry-run", action="store_true", help="print the deterministic plan as JSON without changing files")
    args = parser.parse_args(argv)

    target = args.venv.resolve()
    plan = build_bootstrap_plan(target, install_browser=not args.skip_browser)
    payload = {
        "root": str(ROOT),
        "venv": str(target),
        "isolated": True,
        "commands": plan,
    }
    if args.dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    python = venv_python(target)
    if not python.is_file():
        run(plan[0])
    for command in plan[1:]:
        run(command)

    marker = target / "SOLARIUM_ENVIRONMENT.json"
    marker.write_text(
        json.dumps(
            {
                "schema": 1,
                "project_root": str(ROOT),
                "python": str(python),
                "requirements": ["requirements-dev.txt", "requirements-metadata.txt"],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Isolated environment ready: {target}")
    print("Run: python tools/verify.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
