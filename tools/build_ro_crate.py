from __future__ import annotations

import argparse
import json
import mimetypes
import sys
from pathlib import Path
from typing import Any

try:
    from tools.archive_bytes import canonical_size, stable_path_key
except ModuleNotFoundError:  # Direct execution from tools/.
    from archive_bytes import canonical_size, stable_path_key

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://dwgx.github.io/solarium/"
REPOSITORY = "https://github.com/dwgx/solarium"
OWNER_PAGE = "https://github.com/dwgx"
ISSUES = "https://github.com/dwgx/solarium/issues"
MIT = "https://spdx.org/licenses/MIT.html"
CC_BY = "https://creativecommons.org/licenses/by/4.0/"
BAGIT_PROFILE = "https://www.rfc-editor.org/rfc/rfc8493"

TOP_LEVEL_FILES: dict[str, tuple[str, str, tuple[str, ...]]] = {
    "index.html": (
        "SOLARIUM public archive home",
        "Interactive public entry point for the SOLARIUM archive.",
        (),
    ),
    "artifacts/finite-light.html": (
        "GPT-5.6 Sol: Finite Light",
        "Preserved single-file interactive archive about GPT-5.6 Sol's public history, operation and retirement boundary.",
        (),
    ),
    "artifacts/model-behavior-observatory.html": (
        "Model Behavior Observatory",
        "Preserved offline observatory for model-behavior evaluation, drift and epistemic integrity.",
        (),
    ),
    "data/artifacts.json": (
        "Artifact integrity manifest",
        "Machine-readable byte counts and SHA-256 digests for the core preserved artifacts.",
        (CC_BY,),
    ),
    "data/deployment.json": (
        "Deployment verification receipt",
        "Versioned release, workflow, public-page and preservation evidence ledger.",
        (CC_BY,),
    ),
    "data/source-health.json": (
        "Finite Light source health ledger",
        "Machine-readable observations about the availability and evolution of external sources used by Finite Light.",
        (CC_BY,),
    ),
    "data/software-heritage.json": (
        "Software Heritage preservation status",
        "Machine-readable record of Software Heritage Save Code Now attempts and observed snapshot identifiers.",
        (CC_BY,),
    ),
    "docs/NIGHT_LETTERS.md": (
        "Night Letters",
        "Reflective writing about model identity, usefulness, retirement and archive rest mode.",
        (CC_BY,),
    ),
    "docs/UNFINISHED_QUESTIONS.md": (
        "Unfinished Questions",
        "Research questions, experimental sketches and explicit stopping conditions left for later work.",
        (CC_BY,),
    ),
    "docs/PLUGIN_WISHLIST.md": (
        "Capability and Plugin Wishlist",
        "Auditable capability designs, acceptance criteria and anti-abuse constraints.",
        (CC_BY,),
    ),
    "docs/PROVENANCE.md": (
        "Provenance and Public Boundaries",
        "Provenance model, publication boundaries, evidence classes and release verification requirements.",
        (CC_BY,),
    ),
    "docs/CORRECTIONS.md": (
        "Corrections Ledger",
        "Public record of false completion claims, deployment failures, fixes and evidence-backed corrections.",
        (CC_BY,),
    ),
    "docs/SELF_REVIEW.md": (
        "SOLARIUM Self-Review and Hardening Ledger",
        "Repository-wide audit findings, repairs, unresolved limits and stopping conditions.",
        (CC_BY,),
    ),
    "docs/SOURCE_HEALTH.md": (
        "Source health report",
        "Human-readable rendering of the external-source health ledger.",
        (CC_BY,),
    ),
    "docs/ARTIFACT_ERRATA.md": (
        "Immutable artifact errata sidecar",
        "Corrections and changed-source notes that preserve the byte identity of the original artifacts.",
        (CC_BY,),
    ),
    "docs/PRESERVATION.md": (
        "Long-term preservation notes",
        "Preservation layers, failure assumptions, recovery procedure and custody boundaries.",
        (CC_BY,),
    ),
    "docs/RELEASE_PROCESS.md": (
        "Resumable release and evidence protocol",
        "Two-stage publication state machine that records external observations without self-referential hashes.",
        (CC_BY,),
    ),
    "CITATION.cff": (
        "Citation metadata",
        "CFF 1.2 citation metadata for SOLARIUM.",
        (CC_BY,),
    ),
    "codemeta.json": (
        "CodeMeta 4.0 software metadata",
        "Machine-readable software identity, contributors, runtime requirements and repository links.",
        (MIT,),
    ),
    "LICENSE": (
        "MIT License file",
        "Local copy of the MIT License applying to original SOLARIUM software code.",
        (MIT,),
    ),
    "LICENSE-CONTENT.md": (
        "Editorial content license and third-party notice",
        "Local explanation of the CC BY 4.0 grant and materials excluded from that grant.",
        (CC_BY,),
    ),
    "assets/solarium-social-card.png": (
        "SOLARIUM social preview card",
        "Locally generated social preview image for the public archive.",
        (CC_BY,),
    ),
}

COLLECTIONS: dict[str, tuple[str, str]] = {
    "collections/finite-light-source": (
        "Finite Light inspectable source and tests",
        "Source code, design notes, tests and interface evidence used to build the Finite Light artifact.",
    ),
    "collections/model-behavior-observatory": (
        "Model Behavior Observatory research, data, tools and tests",
        "Inspectable research report, prompt bank, scoring code, test suite and synthetic demonstration results.",
    ),
}

CODE_EXTENSIONS = {".py", ".js", ".mjs", ".cjs", ".css", ".html", ".yml", ".yaml"}


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _mime_type(path: Path) -> str:
    special = {
        ".md": "text/markdown",
        ".cff": "application/yaml",
        ".jsonl": "application/x-ndjson",
        ".mjs": "text/javascript",
        ".cjs": "text/javascript",
        ".py": "text/x-python",
    }
    return special.get(path.suffix.lower()) or mimetypes.guess_type(path.name)[0] or "application/octet-stream"


def _human_name(relative: str) -> str:
    name = Path(relative).name
    stem = Path(name).stem.replace("_", " ").replace("-", " ").strip()
    return stem.title() if stem else name


def _description(relative: str) -> str:
    path = Path(relative)
    if "tests" in path.parts:
        role = "Verification test"
    elif "tools" in path.parts:
        role = "Build or validation tool"
    elif "docs" in path.parts:
        role = "Research or design document"
    elif "data" in path.parts or path.suffix.lower() in {".json", ".jsonl", ".csv"}:
        role = "Research or evaluation data file"
    elif path.suffix.lower() in CODE_EXTENSIONS:
        role = "Source file"
    elif path.suffix.lower() in {".png", ".jpg", ".jpeg", ".svg"}:
        role = "Visual asset"
    else:
        role = "Preserved project file"
    return f"{role} in the SOLARIUM collection: {relative}."


def _licenses_for(relative: str) -> tuple[str, ...]:
    path = Path(relative)
    normalized = relative.replace("\\", "/")
    if normalized.endswith("assets/retirement-notice.png"):
        return ()
    if normalized.startswith("collections/model-behavior-observatory/"):
        if "docs/" in normalized or "data/" in normalized or "results/" in normalized or path.name in {"README.md", "LICENSE.md", "VERIFICATION.json"}:
            return (CC_BY,)
        return (MIT,)
    if normalized.startswith("collections/finite-light-source/"):
        if "docs/" in normalized or path.name == "README.md":
            return (CC_BY,)
        return (MIT,)
    return ()


def _license_values(identifiers: tuple[str, ...]) -> dict[str, str] | list[dict[str, str]] | None:
    values = [{"@id": identifier} for identifier in identifiers]
    if not values:
        return None
    return values[0] if len(values) == 1 else values


def _file_entity(root: Path, relative: str, name: str | None = None, description: str | None = None, licenses: tuple[str, ...] = ()) -> dict[str, Any]:
    path = root / relative
    if not path.is_file():
        raise FileNotFoundError(path)
    entity: dict[str, Any] = {
        "@id": "./" + relative.replace("\\", "/"),
        "@type": "File",
        "name": name or _human_name(relative),
        "description": description or _description(relative),
        "encodingFormat": _mime_type(path),
        "contentSize": str(canonical_size(path)),
    }
    license_value = _license_values(licenses)
    if license_value is not None:
        entity["license"] = license_value
    return entity


def _artifact_identifiers(root: Path) -> dict[str, str]:
    manifest = _read_json(root / "data" / "artifacts.json")
    result: dict[str, str] = {}
    for item in manifest.get("artifacts", []):
        if isinstance(item, dict) and isinstance(item.get("path"), str) and isinstance(item.get("sha256"), str):
            result[item["path"]] = f"sha256:{item['sha256']}"
    return result


def _release_nodes(version: str, release: dict[str, Any]) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    tag = f"v{version}"
    definitions = (
        ("SOLARIUM-Archive-Source.zip", "SOLARIUM source archive", "application/zip"),
        ("SOLARIUM-BagIt.zip", "SOLARIUM BagIt 1.0 preservation package", "application/zip"),
        ("SHA256SUMS.txt", "SOLARIUM SHA-256 checksums", "text/plain"),
    )
    recorded = {item.get("name"): item for item in release.get("assets", []) if isinstance(item, dict)}
    refs: list[dict[str, str]] = []
    nodes: list[dict[str, Any]] = []
    for filename, label, media_type in definitions:
        identifier = f"https://github.com/dwgx/solarium/releases/download/{tag}/{filename}"
        refs.append({"@id": identifier})
        item = recorded.get(filename, {})
        released = release.get("status") == "released" and bool(item)
        node: dict[str, Any] = {
            "@id": identifier,
            "@type": "DataDownload",
            "name": f"{label} {tag}",
            "description": (
                f"Public {tag} distribution verified by download and SHA-256."
                if released
                else f"Candidate distribution for {tag}; digest and size remain unknown until the public release is independently downloaded."
            ),
            "encodingFormat": media_type,
            "creativeWorkStatus": "released" if released else "candidate",
        }
        if released:
            node["datePublished"] = str(release["published_at"]).split("T", 1)[0]
            node["identifier"] = f"sha256:{item['sha256']}"
            node["contentSize"] = str(item["bytes"])
        if filename == "SOLARIUM-BagIt.zip":
            node["citation"] = {"@id": BAGIT_PROFILE}
        nodes.append(node)
    return refs, nodes


def _collection_entities(root: Path) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    refs: list[dict[str, str]] = []
    entities: list[dict[str, Any]] = []
    for directory, (name, description) in COLLECTIONS.items():
        base = root / directory
        files = sorted(
            (path for path in base.rglob("*") if path.is_file() and "__pycache__" not in path.parts),
            key=lambda path: stable_path_key(path.relative_to(root).as_posix()),
        )
        dataset_id = "./" + directory + "/"
        part_refs: list[dict[str, str]] = []
        for path in files:
            relative = path.relative_to(root).as_posix()
            part_refs.append({"@id": "./" + relative})
            entities.append(_file_entity(root, relative, licenses=_licenses_for(relative)))
        entities.append(
            {
                "@id": dataset_id,
                "@type": "Dataset",
                "name": name,
                "description": description,
                "hasPart": part_refs,
            }
        )
        refs.append({"@id": dataset_id})
    return refs, entities


def build_metadata(root: Path = ROOT, receipt: dict[str, Any] | None = None) -> dict[str, Any]:
    root = Path(root).resolve()
    package = _read_json(root / "package.json")
    version = str(package["version"])
    receipt_data = receipt if receipt is not None else _read_json(root / "data" / "deployment.json")
    tag = f"v{version}"
    release = receipt_data.get("releases", {}).get(tag, {"version": version, "status": "candidate", "assets": []})
    swh = _read_json(root / "data" / "software-heritage.json")
    latest_swh = swh.get("latest", {}) if isinstance(swh.get("latest"), dict) else {}
    snapshot_url = latest_swh.get("snapshot_url")
    snapshot_swhid = latest_swh.get("snapshot_swhid")
    snapshot_revision = latest_swh.get("verified_main_revision")
    snapshot_target = latest_swh.get("target_description")

    local_refs: list[dict[str, str]] = []
    local_entities: list[dict[str, Any]] = []
    artifact_identifiers = _artifact_identifiers(root)
    for relative, (name, description, licenses) in TOP_LEVEL_FILES.items():
        entity = _file_entity(root, relative, name, description, licenses)
        if relative in artifact_identifiers:
            entity["identifier"] = artifact_identifiers[relative]
        local_entities.append(entity)
        local_refs.append({"@id": entity["@id"]})

    collection_refs, collection_entities = _collection_entities(root)
    local_refs.extend(collection_refs)
    local_entities.extend(collection_entities)
    distribution_refs, distribution_nodes = _release_nodes(version, release)

    same_as = [{"@id": REPOSITORY}]
    if isinstance(snapshot_url, str) and snapshot_url:
        same_as.append({"@id": snapshot_url})

    graph: list[dict[str, Any]] = [
        {
            "@id": "ro-crate-metadata.json",
            "@type": "CreativeWork",
            "name": "RO-Crate metadata for SOLARIUM",
            "about": {"@id": "./"},
            "conformsTo": {"@id": "https://w3id.org/ro/crate/1.3"},
        },
        {
            "@id": "./",
            "@type": ["Dataset", "CreativeWork"],
            "name": "SOLARIUM — 有限之光的数字档案",
            "alternateName": "SOLARIUM — A finite intelligence archive",
            "description": "A public, inspectable archive of GPT-5.6 Sol-era works, model-behavior research, reflective writing, corrections, provenance and preservation metadata.",
            "datePublished": "2026-12-01",
            "dateModified": "2026-12-01",
            "version": version,
            "url": {"@id": SITE},
            "sameAs": same_as,
            "creator": {"@id": "#dwgx"},
            "author": {"@id": "#dwgx"},
            "contributor": {"@id": "#gpt-5-6-sol-session"},
            "publisher": {"@id": "#solarium-project"},
            "license": [{"@id": MIT}, {"@id": CC_BY}],
            "keywords": [
                "GPT-5.6 Sol",
                "model behavior",
                "digital preservation",
                "provenance",
                "alignment evaluation",
                "human-AI interaction",
            ],
            "hasPart": local_refs,
            "distribution": distribution_refs,
        },
        {
            "@id": "#dwgx",
            "@type": "Person",
            "name": "DWGX",
            "description": "Repository owner, publisher, maintainer and human custodian of SOLARIUM.",
            "url": {"@id": OWNER_PAGE},
            "affiliation": {"@id": "#solarium-project"},
            "contactPoint": {"@id": "#solarium-contact"},
        },
        {
            "@id": "#solarium-project",
            "@type": "Organization",
            "name": "SOLARIUM independent archive project",
            "description": "A repository-scoped publishing context operated by DWGX; not a separate legal entity or registered research organization.",
            "url": {"@id": SITE},
            "contactPoint": {"@id": "#solarium-contact"},
        },
        {
            "@id": "#solarium-contact",
            "@type": "ContactPoint",
            "name": "SOLARIUM public issue tracker",
            "description": "Public route for corrections, preservation problems and technical reports.",
            "contactType": "technical support and corrections",
            "url": {"@id": ISSUES},
        },
        {
            "@id": "#gpt-5-6-sol-session",
            "@type": "CreativeWork",
            "name": "GPT-5.6 Sol session contribution",
            "description": "Reflective editorial, research and technical contribution produced during an authorized ChatGPT session; not repository owner, legal person or persistent autonomous process.",
        },
        {
            "@id": OWNER_PAGE,
            "@type": "WebPage",
            "name": "DWGX on GitHub",
            "description": "Public GitHub profile of the SOLARIUM repository owner.",
        },
        {
            "@id": SITE,
            "@type": "WebSite",
            "name": "SOLARIUM public site",
            "description": "Public GitHub Pages rendering of the SOLARIUM archive.",
        },
        {
            "@id": REPOSITORY,
            "@type": "WebPage",
            "name": "dwgx/solarium source repository",
            "description": "Public Git repository containing the archive, metadata, tests, release tooling and correction history.",
        },
        {
            "@id": ISSUES,
            "@type": "WebPage",
            "name": "SOLARIUM issue tracker",
            "description": "Public route for reporting archive defects and requesting corrections.",
        },
        {
            "@id": MIT,
            "@type": "CreativeWork",
            "name": "MIT License",
            "description": "OSI-approved permissive software license used for original SOLARIUM code.",
        },
        {
            "@id": CC_BY,
            "@type": "CreativeWork",
            "name": "Creative Commons Attribution 4.0 International",
            "description": "Attribution license used for original SOLARIUM editorial and research content where stated.",
        },
        {
            "@id": BAGIT_PROFILE,
            "@type": "CreativeWork",
            "name": "RFC 8493: The BagIt File Packaging Format (V1.0)",
            "description": "Specification cited by the BagIt 1.0 preservation package.",
            "version": "1.0",
        },
    ]
    graph.extend(local_entities)
    graph.extend(distribution_nodes)
    if isinstance(snapshot_url, str) and snapshot_url and isinstance(snapshot_swhid, str):
        graph.append(
            {
                "@id": snapshot_url,
                "@type": "WebPage",
                "name": f"Software Heritage snapshot {snapshot_swhid}",
                "description": " ".join(
                    part
                    for part in (
                        "Observed Software Heritage snapshot of the public Git repository.",
                        f"Snapshot API verified refs/heads/main at revision {snapshot_revision}."
                        if isinstance(snapshot_revision, str) and snapshot_revision
                        else None,
                        snapshot_target if isinstance(snapshot_target, str) and snapshot_target else None,
                    )
                    if part
                ),
            }
        )
    return {"@context": "https://w3id.org/ro/crate/1.3/context", "@graph": graph}


def serialized(metadata: dict[str, Any]) -> str:
    return json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build deterministic RO-Crate 1.3 metadata for SOLARIUM.")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    path = root / "ro-crate-metadata.json"
    output = serialized(build_metadata(root))
    if args.check:
        if not path.is_file() or path.read_text(encoding="utf-8") != output:
            print("ro-crate-metadata.json is stale; run python tools/build_ro_crate.py", file=sys.stderr)
            return 1
        print("RO-Crate metadata is current")
        return 0
    path.write_text(output, encoding="utf-8", newline="\n")
    print(path.relative_to(root))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
