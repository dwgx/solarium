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


def venv_bin(venv: Path) -> Path:
    venv = Path(venv).resolve()
    return venv / ("Scripts" if os.name == "nt" else "bin")


def build_verification_plan(venv: Path) -> list[list[str]]:
    python = str(venv_python(Path(venv).resolve()))
    return [
        ["npm", "test"],
        [python, "tools/build_ro_crate.py", "--check"],
        ["cffconvert", "--validate"],
        [python, "tools/validate_ro_crate.py"],
    ]


def verification_environment(venv: Path) -> dict[str, str]:
    target = Path(venv).resolve()
    env = os.environ.copy()
    env["VIRTUAL_ENV"] = str(target)
    env["PATH"] = str(venv_bin(target)) + os.pathsep + env.get("PATH", "")
    env["PYTHONUTF8"] = "1"
    return env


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
    parser = argparse.ArgumentParser(description="Run SOLARIUM's complete validation suite in the project virtual environment.")
    parser.add_argument("--venv", type=Path, default=DEFAULT_VENV, help="virtual environment path (default: .venv)")
    parser.add_argument("--dry-run", action="store_true", help="print planned commands without running them")
    args = parser.parse_args(argv)

    target = args.venv.resolve()
    python = venv_python(target)
    if not python.is_file():
        print(
            f"Missing isolated environment: {target}. Run `python tools/bootstrap.py --venv {target}` first.",
            file=sys.stderr,
        )
        return 2

    plan = build_verification_plan(target)
    if args.dry_run:
        print(
            json.dumps(
                {
                    "root": str(ROOT),
                    "venv": str(target),
                    "python": str(python),
                    "isolated": True,
                    "commands": plan,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    env = verification_environment(target)
    for command in plan:
        resolved = resolve_command(command, env)
        print("+", subprocess.list2cmdline(resolved), flush=True)
        subprocess.run(resolved, cwd=ROOT, env=env, check=True)
    print("SOLARIUM verification completed successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
