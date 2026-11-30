#!/usr/bin/env python3
"""Offline manifest checks for the Enterprise Reference Build pilot."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import uuid


ROOT = Path(__file__).resolve().parents[2]
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
COMMIT = re.compile(r"[0-9a-f]{40}\Z")
WORKSPACE_NAME = re.compile(r"wksp_Zava_EnterpriseReference_[A-Za-z0-9]+_Build\Z")


class Invalid(ValueError):
    pass


def pairs(values):
    result = {}
    for key, value in values:
        if key in result:
            raise Invalid(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def obj(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise Invalid(f"{label} must contain exactly: {', '.join(keys)}")
    return value


def text(value, label):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise Invalid(f"{label} must be a non-empty, trimmed string")
    return value


def identifier(value, label):
    text(value, label)
    try:
        parsed = uuid.UUID(value)
    except ValueError as exc:
        raise Invalid(f"{label} must be a UUID") from exc
    if str(parsed) != value or parsed.int == 0:
        raise Invalid(f"{label} must be a non-zero canonical lowercase UUID")
    return value


def assignments(value, roles, label):
    if not isinstance(value, list) or not value:
        raise Invalid(f"{label} must be a non-empty list")
    found = {}
    for entry in value:
        obj(entry, ("principal_id", "role"), label + " entry")
        principal = identifier(entry["principal_id"], label + " principal_id")
        if entry["role"] not in roles:
            raise Invalid(f"invalid {label} role")
        if principal in found:
            raise Invalid(f"duplicate principal in {label}")
        found[principal] = entry["role"]
    return found


def git(*args):
    try:
        return subprocess.run(
            ["git", "-C", str(ROOT), *args], check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise Invalid("source commit or tracked artifact is unavailable locally") from exc


def validate(manifest):
    obj(manifest, ("manifest_version", "environment", "tenant_id", "capacity",
                   "workspace", "lakehouse", "owner_id", "operator_id",
                   "workspace_assignments", "capacity_assignments",
                   "approval_reference", "source", "fixture"), "manifest")
    if type(manifest["manifest_version"]) is not int or manifest["manifest_version"] != 1:
        raise Invalid("unsupported manifest version")
    if manifest["environment"] != "Build":
        raise Invalid("only the Build environment is supported")
    identifier(manifest["tenant_id"], "tenant_id")
    capacity = obj(manifest["capacity"], ("name", "id", "region"), "capacity")
    if capacity["name"] != "fabcapzavadev":
        raise Invalid("capacity must be fabcapzavadev")
    identifier(capacity["id"], "capacity.id")
    text(capacity["region"], "capacity.region")
    workspace = obj(manifest["workspace"], ("key", "name"), "workspace")
    lakehouse = obj(manifest["lakehouse"], ("key", "name"), "lakehouse")
    if workspace["key"] != "enterprise-reference" or lakehouse["key"] != "enterprise-reference-lakehouse":
        raise Invalid("unexpected logical key")
    if not WORKSPACE_NAME.fullmatch(text(workspace["name"], "workspace.name")):
        raise Invalid("workspace.name must follow wksp_Zava_EnterpriseReference_<purpose>_Build")
    text(lakehouse["name"], "lakehouse.name")
    if workspace["name"].casefold() == lakehouse["name"].casefold():
        raise Invalid("workspace and lakehouse names must be distinct")
    owner = identifier(manifest["owner_id"], "owner_id")
    operator = identifier(manifest["operator_id"], "operator_id")
    workspace_roles = assignments(manifest["workspace_assignments"],
                                  {"Admin", "Member", "Contributor", "Viewer"},
                                  "workspace_assignments")
    capacity_roles = assignments(manifest["capacity_assignments"],
                                 {"Admin", "Contributor"}, "capacity_assignments")
    if workspace_roles.get(owner) != "Admin" or workspace_roles.get(operator) != "Admin":
        raise Invalid("owner and operator must be assigned workspace Admin")
    if operator not in capacity_roles:
        raise Invalid("operator must be assigned capacity Admin or Contributor")
    text(manifest["approval_reference"], "approval_reference")
    source = obj(manifest["source"], ("commit", "review_reference", "generator_version",
                                      "config_schema", "config", "hierarchy", "name_catalog"), "source")
    commit = text(source["commit"], "source.commit")
    if not COMMIT.fullmatch(commit) or git("cat-file", "-t", commit).strip() != b"commit":
        raise Invalid("source.commit must be a full available commit SHA")
    text(source["review_reference"], "source.review_reference")
    if source["generator_version"] != "2.1" or type(source["config_schema"]) is not int or source["config_schema"] != 2:
        raise Invalid("generator 2.1 and config schema 2 are required")
    paths = set()
    for key in ("config", "hierarchy", "name_catalog"):
        artifact = obj(source[key], ("path", "sha256"), "source." + key)
        path = text(artifact["path"], "source." + key + ".path")
        parts = PurePosixPath(path)
        if parts.is_absolute() or any(p in ("", ".", "..") for p in path.split("/")) or ":" in path or "\\" in path:
            raise Invalid("artifact paths must be repository-relative Git paths")
        if path in paths:
            raise Invalid("source artifact paths must be distinct")
        paths.add(path)
        digest = text(artifact["sha256"], "source." + key + ".sha256")
        if not SHA256.fullmatch(digest):
            raise Invalid("artifact fingerprint must be a lowercase SHA-256")
        if git("cat-file", "-t", f"{commit}:{path}").strip() != b"blob":
            raise Invalid(f"source.{key} must be a tracked file")
        if hashlib.sha256(git("show", f"{commit}:{path}")).hexdigest() != digest:
            raise Invalid(f"source.{key} fingerprint mismatch")
    fixture = obj(manifest["fixture"], ("seed", "baseline_date", "as_of_date",
                                        "households", "local_policy_cap"), "fixture")
    expected = {"seed": 27001, "baseline_date": "2026-01-01",
                "as_of_date": "2026-09-30", "households": 20, "local_policy_cap": 100}
    if any(type(fixture[k]) is not type(v) or fixture[k] != v for k, v in expected.items()):
        raise Invalid("fixture must use the pilot defaults and local cap")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--dry-run", action="store_true",
                        help="check the manifest and report live target validation blockers")
    args = parser.parse_args()
    try:
        with args.manifest.open(encoding="utf-8") as handle:
            manifest = json.load(handle, object_pairs_hook=pairs)
        validate(manifest)
    except (OSError, UnicodeError, json.JSONDecodeError, Invalid, TypeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print("Offline manifest and pinned artifact fingerprints valid; approval and live state not verified.")
    if args.dry_run:
        print("BLOCKED: live identity, capacity, names, effective permissions and approval have not been verified; no deployment implementation exists.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
