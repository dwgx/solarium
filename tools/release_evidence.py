from __future__ import annotations

import argparse
import copy
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
SWHID = re.compile(r"^swh:1:snp:[0-9a-f]{40}$")
ASSET_NAMES = {
    "SOLARIUM-Archive-Source.zip",
    "SOLARIUM-BagIt.zip",
    "SHA256SUMS.txt",
}
REQUIRED_PUBLIC_FILES = {
    "index.html",
    "artifacts/finite-light.html",
    "artifacts/model-behavior-observatory.html",
    "codemeta.json",
    "data/source-health.json",
    "data/software-heritage.json",
    "ro-crate-metadata.json",
    "sw.js",
}


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _json_bytes(value: dict[str, Any], *, sort_keys: bool = False) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=sort_keys) + "\n"
    ).encode("utf-8")


def _atomic_replace(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _write_pair(root: Path, receipt: dict[str, Any], crate: dict[str, Any]) -> bool:
    receipt_path = root / "data" / "deployment.json"
    crate_path = root / "ro-crate-metadata.json"
    receipt_bytes = _json_bytes(receipt)
    crate_bytes = _json_bytes(crate, sort_keys=True)
    before_receipt = receipt_path.read_bytes()
    before_crate = crate_path.read_bytes()
    if receipt_bytes == before_receipt and crate_bytes == before_crate:
        return False
    try:
        _atomic_replace(receipt_path, receipt_bytes)
        _atomic_replace(crate_path, crate_bytes)
    except Exception:
        _atomic_replace(receipt_path, before_receipt)
        _atomic_replace(crate_path, before_crate)
        raise
    return True


def _require_hex(value: Any, pattern: re.Pattern[str], label: str) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"{label} must match {pattern.pattern}")
    return value


def _require_success_workflow(workflows: dict[str, Any], name: str, expected_sha: str) -> None:
    workflow = workflows.get(name)
    if not isinstance(workflow, dict):
        raise ValueError(f"missing {name} workflow")
    if workflow.get("conclusion") != "success":
        raise ValueError(f"{name} workflow must conclude success")
    if workflow.get("head_sha") != expected_sha:
        raise ValueError(f"{name} workflow head_sha must equal the release commit")
    if not isinstance(workflow.get("id"), int) or workflow["id"] <= 0:
        raise ValueError(f"{name} workflow id must be a positive integer")
    if not isinstance(workflow.get("url"), str) or "/actions/runs/" not in workflow["url"]:
        raise ValueError(f"{name} workflow URL is invalid")


def _validate_public_pages(public: dict[str, Any], release_commit: str) -> None:
    if public.get("tested_commit") != release_commit:
        raise ValueError("public_pages.tested_commit must equal the release commit")
    if public.get("exact_file_matches") is not True:
        raise ValueError("public pages must exactly match the release commit")
    for viewport in ("mobile", "desktop"):
        result = public.get(viewport)
        if not isinstance(result, dict):
            raise ValueError(f"missing public_pages.{viewport}")
        if result.get("overflow") is not False:
            raise ValueError(f"public_pages.{viewport} must have no horizontal overflow")
        if result.get("normal_console_errors") != []:
            raise ValueError(f"public_pages.{viewport} must have no console errors")
        if result.get("axe_blocking") != []:
            raise ValueError(f"public_pages.{viewport} must have no blocking axe findings")
    offline = public.get("offline")
    if not isinstance(offline, dict) or offline.get("home_reload") is not True:
        raise ValueError("offline home reload must succeed")
    if offline.get("deep_asset_reload") is not True:
        raise ValueError("offline deep asset reload must succeed")
    deep_404 = public.get("deep_404")
    if not isinstance(deep_404, dict) or deep_404.get("status") != 404:
        raise ValueError("deep 404 verification must return HTTP 404")
    if deep_404.get("home_href") != "/solarium/":
        raise ValueError("deep 404 home link must target /solarium/")
    verified_files = public.get("verified_files")
    if not isinstance(verified_files, list):
        raise ValueError("public_pages.verified_files must be a list")
    records = {item.get("path"): item for item in verified_files if isinstance(item, dict)}
    missing = REQUIRED_PUBLIC_FILES - set(records)
    if missing:
        raise ValueError(f"public_pages.verified_files is missing: {sorted(missing)}")
    for path in sorted(REQUIRED_PUBLIC_FILES):
        item = records[path]
        if item.get("status") != 200:
            raise ValueError(f"public file {path} must return HTTP 200")
        if not isinstance(item.get("bytes"), int) or item["bytes"] <= 0:
            raise ValueError(f"public file {path} must have a positive byte count")
        _require_hex(item.get("sha256"), HEX64, f"public file {path} sha256")
        if item.get("exact_repo_match") is not True:
            raise ValueError(f"public file {path} must exactly match the release repository file")


def _validate_github_release(
    value: Any,
    *,
    tag: str,
    release_commit: str,
    assets: list[dict[str, Any]],
) -> None:
    if not isinstance(value, dict):
        raise ValueError("github_release must record an actual result")
    release_id = value.get("release_id")
    if not isinstance(release_id, int) or release_id <= 0:
        raise ValueError("github_release.release_id must be a positive integer")
    if value.get("immutable") is not True:
        raise ValueError("github_release.immutable must be true")
    if value.get("attestation_verified") is not True:
        raise ValueError("github_release.attestation_verified must be true")
    if value.get("api_version") != "2026-03-10":
        raise ValueError("github_release.api_version must be 2026-03-10")
    if value.get("attested_tag") != tag:
        raise ValueError("github_release.attested_tag must match the release tag")
    if value.get("attested_commit") != release_commit:
        raise ValueError("github_release.attested_commit must equal the release commit")
    observed_at = value.get("observed_at")
    if not isinstance(observed_at, str) or not observed_at:
        raise ValueError("github_release.observed_at is required")

    expected = {item["name"]: f"sha256:{item['sha256']}" for item in assets}
    attested = value.get("attested_assets")
    if not isinstance(attested, list):
        raise ValueError("github_release.attested_assets must be a list")
    records = {
        item.get("name"): item.get("digest")
        for item in attested
        if isinstance(item, dict)
    }
    if set(records) != set(expected):
        raise ValueError("github_release attested asset names must match release assets")
    for name, digest in expected.items():
        if records[name] != digest:
            raise ValueError(f"github_release attested asset digest mismatch: {name}")


def _validate_swh(value: Any) -> None:
    if not isinstance(value, dict):
        raise ValueError("software_heritage_follow_up must record an actual result")
    status = value.get("status")
    if status not in {"succeeded", "failed", "rate_limited", "pending"}:
        raise ValueError("software_heritage_follow_up status must be succeeded, failed, rate_limited, or pending")
    if status == "pending":
        request_id = value.get("request_id")
        expected_url = f"https://archive.softwareheritage.org/api/1/origin/save/{request_id}/"
        if not isinstance(request_id, int) or request_id <= 0:
            raise ValueError("pending Software Heritage request_id must be a positive integer")
        if value.get("request_url") != expected_url:
            raise ValueError("pending Software Heritage request_url does not match request_id")
        if value.get("save_request_status") != "accepted":
            raise ValueError("pending Software Heritage request must be accepted")
        if value.get("save_task_status") not in {"pending", "scheduled"}:
            raise ValueError("pending Software Heritage save_task_status must be pending or scheduled")
        if value.get("snapshot_swhid") is not None or value.get("snapshot_url") is not None:
            raise ValueError("pending Software Heritage request must not invent a snapshot")
    if status == "succeeded":
        raw_swhid = value.get("snapshot_swhid")
        if not isinstance(raw_swhid, str) or not SWHID.fullmatch(raw_swhid):
            raise ValueError("Software Heritage snapshot SWHID is invalid")
        swhid = _require_hex(raw_swhid.removeprefix("swh:1:snp:"), HEX40, "Software Heritage snapshot digest")
        expected = f"swh:1:snp:{swhid}"
        if value.get("snapshot_swhid") != expected:
            raise ValueError("Software Heritage snapshot SWHID is invalid")
        if value.get("snapshot_url") != f"https://archive.softwareheritage.org/{expected}":
            raise ValueError("Software Heritage snapshot URL does not match its SWHID")
    if not isinstance(value.get("observed_at"), str) or not value["observed_at"]:
        raise ValueError("software_heritage_follow_up must include observed_at")


def validate_observation(root: Path, observation: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    root = Path(root)
    receipt = _read_json(root / "data" / "deployment.json")
    crate = _read_json(root / "ro-crate-metadata.json")
    if observation.get("schema") != 2:
        raise ValueError("release observation schema must be 2")
    current = receipt.get("current_main")
    if not isinstance(current, dict):
        raise ValueError("deployment receipt is missing current_main")
    version = current.get("version")
    tag = current.get("release_tag")
    if observation.get("version") != version or observation.get("tag") != tag:
        raise ValueError("release observation version/tag does not match current_main")
    expected_release_url = f"https://github.com/dwgx/solarium/releases/tag/{tag}"
    if observation.get("release_url") != expected_release_url:
        raise ValueError("release observation URL does not match the current tag")

    release_commit = _require_hex(observation.get("release_commit"), HEX40, "release_commit")
    pull_request = observation.get("pull_request")
    if not isinstance(pull_request, dict) or pull_request.get("merge_commit") != release_commit:
        raise ValueError("pull request merge_commit must equal the release commit")
    _require_hex(pull_request.get("base_commit"), HEX40, "pull_request.base_commit")
    _require_hex(pull_request.get("head_commit"), HEX40, "pull_request.head_commit")
    if not isinstance(pull_request.get("number"), int) or pull_request["number"] <= 0:
        raise ValueError("pull request number must be positive")

    workflows = observation.get("workflows")
    if not isinstance(workflows, dict):
        raise ValueError("workflows must be an object")
    _require_success_workflow(workflows, "pr_verify", pull_request["head_commit"])
    _require_success_workflow(workflows, "main_verify", release_commit)
    _require_success_workflow(workflows, "pages", release_commit)

    assets = observation.get("assets")
    if not isinstance(assets, list) or {item.get("name") for item in assets if isinstance(item, dict)} != set(ASSET_NAMES):
        raise ValueError("assets must contain the three expected release files")
    for item in assets:
        if not isinstance(item, dict):
            raise ValueError("each asset must be an object")
        name = item["name"]
        if not isinstance(item.get("bytes"), int) or item["bytes"] <= 0:
            raise ValueError(f"asset {name} must have a positive byte count")
        _require_hex(item.get("sha256"), HEX64, f"asset {name} sha256")
        expected_url = f"https://github.com/dwgx/solarium/releases/download/{tag}/{name}"
        if item.get("url") != expected_url:
            raise ValueError(f"asset {name} URL does not match the release tag")
        if item.get("public_download_verified") is not True:
            raise ValueError(f"asset {name} public download must be verified")

    _validate_github_release(
        observation.get("github_release"),
        tag=tag,
        release_commit=release_commit,
        assets=assets,
    )

    public = observation.get("public_pages")
    if not isinstance(public, dict):
        raise ValueError("public_pages must be an object")
    _validate_public_pages(public, release_commit)
    _validate_swh(observation.get("software_heritage_follow_up"))

    existing = receipt.get("releases", {}).get(tag)
    if not isinstance(existing, dict):
        raise ValueError(f"deployment receipt is missing release entry {tag}")
    recorded = existing.get("release_commit")
    if recorded is not None and recorded != release_commit:
        raise ValueError("conflicting release observation: release_commit is already recorded")
    if current.get("observed_commit") is not None and current["observed_commit"] != release_commit:
        raise ValueError("conflicting release observation: current_main observed_commit differs")
    return receipt, crate


def _released_crate(crate: dict[str, Any], observation: dict[str, Any], receipt_bytes: bytes) -> dict[str, Any]:
    result = copy.deepcopy(crate)
    graph = {item["@id"]: item for item in result["@graph"]}
    published_date = observation["published_at"].split("T", 1)[0]
    for asset in observation["assets"]:
        node = graph.get(asset["url"])
        if node is None:
            raise ValueError(f"RO-Crate is missing release distribution node: {asset['url']}")
        node["identifier"] = f"sha256:{asset['sha256']}"
        node["contentSize"] = str(asset["bytes"])
        node["creativeWorkStatus"] = "released"
        node["datePublished"] = published_date
        node["description"] = f"Public {observation['tag']} distribution verified by download and SHA-256."
    deployment = graph.get("./data/deployment.json")
    if deployment is None:
        raise ValueError("RO-Crate is missing ./data/deployment.json")
    deployment["contentSize"] = str(len(receipt_bytes))
    return result


def _receipt_updated_crate(crate: dict[str, Any], receipt_bytes: bytes) -> dict[str, Any]:
    result = copy.deepcopy(crate)
    graph = {item["@id"]: item for item in result["@graph"]}
    deployment = graph.get("./data/deployment.json")
    if deployment is None:
        raise ValueError("RO-Crate is missing ./data/deployment.json")
    deployment["contentSize"] = str(len(receipt_bytes))
    return result

def apply_observation(root: Path, observation: dict[str, Any]) -> dict[str, Any]:
    root = Path(root)
    receipt, crate = validate_observation(root, observation)
    updated = copy.deepcopy(receipt)
    tag = observation["tag"]
    release = updated["releases"][tag]
    release.update(
        {
            "status": "released",
            "release_commit": observation["release_commit"],
            "release_url": observation["release_url"],
            "published_at": observation["published_at"],
            "pull_request": observation["pull_request"],
            "workflows": observation["workflows"],
            "assets": observation["assets"],
            "public_pages": observation["public_pages"],
            "software_heritage_follow_up": observation["software_heritage_follow_up"],
            "github_release": observation["github_release"],
        }
    )
    swh = observation["software_heritage_follow_up"]
    updated["preservation"].update(
        {
            "software_heritage_status": swh["status"],
            "software_heritage_request_id": swh.get("request_id"),
            "software_heritage_snapshot_swhid": swh.get("snapshot_swhid"),
            "software_heritage_snapshot_url": swh.get("snapshot_url"),
        }
    )
    updated["current_main"].update(
        {
            "state": "released_observed",
            "working_branch": "main",
            "observed_commit": observation["release_commit"],
            "evidence_commit": None,
            "note": (
                "Public release evidence was independently observed for commit "
                f"{observation['release_commit']}; immutable release, attestation, public "
                "downloads, Pages, browser checks, and preservation follow-up are recorded. "
                "Evidence commit sealing is still pending."
            ),
        }
    )
    receipt_bytes = _json_bytes(updated)
    changed = _write_pair(root, updated, _released_crate(crate, observation, receipt_bytes))
    return {"changed": changed, "state": "released_observed", "tag": tag}


def seal_evidence(root: Path, evidence_commit: str) -> dict[str, Any]:
    root = Path(root)
    evidence_commit = _require_hex(evidence_commit, HEX40, "evidence_commit")
    receipt = _read_json(root / "data" / "deployment.json")
    crate = _read_json(root / "ro-crate-metadata.json")
    current = receipt["current_main"]
    tag = current["release_tag"]
    release = receipt["releases"][tag]
    if release.get("status") != "released" or not release.get("release_commit"):
        raise ValueError("release observation must be applied before evidence can be sealed")
    existing = release.get("evidence_commit")
    if existing is not None and existing != evidence_commit:
        raise ValueError("conflicting evidence commit")
    current_existing = current.get("evidence_commit")
    if current_existing is not None and current_existing != evidence_commit:
        raise ValueError("conflicting current_main evidence commit")
    if current.get("state") not in {"released_observed", "released_evidence"}:
        raise ValueError("current_main is not ready to seal")
    updated = copy.deepcopy(receipt)
    updated["releases"][tag]["evidence_commit"] = evidence_commit
    updated["current_main"]["evidence_commit"] = evidence_commit
    updated["current_main"]["state"] = "released_evidence"
    updated["current_main"]["note"] = (
        "Public release evidence was recorded in prior commit "
        f"{evidence_commit}; this seal references that existing commit to avoid self-reference."
    )
    receipt_bytes = _json_bytes(updated)
    changed = _write_pair(root, updated, _receipt_updated_crate(crate, receipt_bytes))
    return {"changed": changed, "state": "released_evidence", "tag": tag}


def release_status(root: Path, tag: str | None = None) -> dict[str, Any]:
    receipt = _read_json(Path(root) / "data" / "deployment.json")
    current = receipt["current_main"]
    selected = tag or current["release_tag"]
    release = receipt["releases"][selected]
    missing: list[str] = []
    if release.get("status") != "released" or not release.get("release_commit"):
        missing.append("release_observation")
    requirements = release.get("required_integrity") or {}
    github_release = release.get("github_release") or {}
    if requirements.get("immutable_release") is True and github_release.get("immutable") is not True:
        missing.append("immutable_release")
    if requirements.get("release_attestation") is True and github_release.get("attestation_verified") is not True:
        missing.append("release_attestation")
    if not HEX40.fullmatch(str(release.get("evidence_commit") or "")):
        missing.append("sealed_evidence_commit")
    is_current = selected == current.get("release_tag")
    state = current.get("state") if is_current else release.get("status")
    state_complete = current.get("state") == "released_evidence" if is_current else release.get("status") == "released"
    complete = state_complete and not missing
    return {
        "version": release.get("version"),
        "tag": selected,
        "state": state,
        "complete": complete,
        "missing": missing,
        "release_commit": release.get("release_commit"),
        "evidence_commit": release.get("evidence_commit"),
    }


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Apply and seal independently observed SOLARIUM release evidence.")
    parser.add_argument("--root", type=Path, default=ROOT)
    subparsers = parser.add_subparsers(dest="command", required=True)
    status = subparsers.add_parser("status")
    status.add_argument("--tag")
    apply_parser = subparsers.add_parser("apply")
    apply_parser.add_argument("--observation", type=Path, required=True)
    seal = subparsers.add_parser("seal")
    seal.add_argument("--evidence-commit", required=True)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    root = args.root.resolve()
    if args.command == "status":
        result = release_status(root, args.tag)
    elif args.command == "apply":
        result = apply_observation(root, _read_json(args.observation.resolve()))
    else:
        result = seal_evidence(root, args.evidence_commit)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
