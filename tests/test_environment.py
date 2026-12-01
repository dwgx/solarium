from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_tool(name: str):
    path = ROOT / "tools" / f"{name}.py"
    if not path.is_file():
        raise AssertionError(f"missing {path.relative_to(ROOT)}")
    spec = importlib.util.spec_from_file_location(f"solarium_{name}", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class IsolatedEnvironmentTests(unittest.TestCase):
    def test_project_ignores_local_virtual_environment(self) -> None:
        ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn(".venv/", ignored)
        self.assertIn(".superpowers/", ignored)

    def test_readme_promotes_isolated_bootstrap_and_verify(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("python tools/bootstrap.py", readme)
        self.assertIn("python tools/verify.py", readme)
        self.assertIn(".venv", readme)
        self.assertIn("不会修改全局 Python", readme)
        self.assertIn("Python Playwright", readme)
        self.assertIn("Node Playwright", readme)
        self.assertNotIn("python -m pip install -r requirements-dev.txt -r requirements-metadata.txt", readme)

    def test_bootstrap_plan_installs_with_venv_python_only(self) -> None:
        bootstrap = load_tool("bootstrap")
        venv = ROOT / ".venv-audit-test"
        plan = bootstrap.build_bootstrap_plan(venv, install_browser=True)
        expected_python = bootstrap.venv_python(venv)
        pip_commands = [command for command in plan if "pip" in command]
        self.assertGreaterEqual(len(pip_commands), 2)
        for command in pip_commands:
            self.assertEqual(Path(command[0]), expected_python)
        self.assertTrue(any(command[:3] == [str(expected_python), "-m", "playwright"] for command in plan))
        self.assertIn(["npm", "exec", "--", "playwright", "install", "chromium"], plan)
        python_browser_index = plan.index([str(expected_python), "-m", "playwright", "install", "chromium"])
        node_browser_index = plan.index(["npm", "exec", "--", "playwright", "install", "chromium"])
        self.assertLess(python_browser_index, node_browser_index)
        self.assertFalse(any(Path(command[0]) == Path(sys.executable) and "pip" in command for command in plan))

    def test_bootstrap_dry_run_is_machine_readable_and_non_mutating(self) -> None:
        target = ROOT / ".venv-audit-dry-run"
        if target.exists():
            self.fail(f"unexpected pre-existing {target}")
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "bootstrap.py"), "--venv", str(target), "--dry-run"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(Path(payload["venv"]), target.resolve())
        self.assertFalse(target.exists())
        self.assertTrue(payload["isolated"])

    def test_verify_resolves_platform_executables_before_launch(self) -> None:
        verify = load_tool("verify")
        bootstrap = load_tool("bootstrap")
        venv = ROOT / ".venv-audit-test"
        env = verify.verification_environment(venv)
        for module, command in ((verify, ["npm", "test"]), (bootstrap, ["npm", "ci"])):
            resolved = module.resolve_command(command, env)
            self.assertEqual(resolved[1:], command[1:])
            self.assertTrue(Path(resolved[0]).is_file(), resolved[0])
            if os.name == "nt":
                self.assertTrue(resolved[0].lower().endswith(("npm.cmd", "npm.exe")), resolved[0])

    def test_verify_plan_covers_tests_and_metadata_validators(self) -> None:
        verify = load_tool("verify")
        venv = ROOT / ".venv-audit-test"
        plan = verify.build_verification_plan(venv)
        joined = [" ".join(command) for command in plan]
        self.assertTrue(any(command[:2] == ["npm", "test"] for command in plan), joined)
        self.assertTrue(any("tools/build_ro_crate.py --check" in command for command in joined), joined)
        self.assertTrue(any("cffconvert --validate" in command for command in joined), joined)
        self.assertTrue(any("tools/validate_ro_crate.py" in command for command in joined), joined)
        self.assertFalse(any(command and command[0] == "rocrate-validator" for command in plan), joined)

    def test_package_scripts_expose_metadata_and_release_state_tools(self) -> None:
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8-sig"))
        scripts = package["scripts"]
        self.assertEqual(scripts["metadata:rocrate"], "python tools/build_ro_crate.py")
        self.assertEqual(scripts["metadata:rocrate:check"], "python tools/build_ro_crate.py --check")
        self.assertEqual(scripts["test:rocrate"], "python tools/validate_ro_crate.py")
        self.assertEqual(scripts["release:status"], "python tools/release_evidence.py status")

    def test_verify_refuses_missing_project_venv_without_installing(self) -> None:
        missing = ROOT / ".venv-audit-missing"
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "verify.py"), "--venv", str(missing), "--dry-run"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("bootstrap.py", result.stderr)
        self.assertFalse(missing.exists())


if __name__ == "__main__":
    unittest.main()
