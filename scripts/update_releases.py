"""Update pinned plugin commit SHAs to verified newer stable vX.Y.Z Git tags."""

import argparse
import json
import re
import subprocess
from tempfile import TemporaryDirectory

try:
    from scripts import check_releases
except ModuleNotFoundError:
    import check_releases


CATALOG = check_releases.CATALOG
STABLE = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
STABLE_TAG = re.compile(rf"^refs/tags/v({STABLE})$")
VERSION_BASE = re.compile(rf"^({STABLE})(?:-.+)?$")


def version_key(version):
    return tuple(int(part) for part in version.split("."))


def latest_stable_tag(remote_refs):
    refs = {}
    for line in remote_refs.splitlines():
        if not line.strip():
            continue
        parts = line.split()
        if len(parts) != 2:
            raise ValueError(f"unexpected ls-remote line: {line}")
        obj, ref = parts
        refs[ref] = obj

    candidates = []
    for ref, obj in refs.items():
        match = STABLE_TAG.fullmatch(ref)
        if not match:
            continue
        version = match[1]
        sha = refs.get(f"{ref}^{{}}", obj)
        if not re.fullmatch(r"[a-f0-9]{40}", sha):
            raise ValueError(f"invalid commit SHA for {ref}: {sha}")
        candidates.append((version_key(version), version, sha))

    if not candidates:
        raise ValueError("no stable vX.Y.Z tags found")
    _, version, sha = max(candidates)
    return version, sha


def find_update(entry):
    name, source = entry["name"], entry["source"]
    url, path, pinned_sha = source["url"], source["path"], source["sha"]
    with TemporaryDirectory(prefix="agent-plugin-update-") as root:
        check_releases.git(root, "init", "--bare", "--quiet", "--template=")
        remote_refs = check_releases.git(root, "ls-remote", "--tags", url)
        latest_version, latest_sha = latest_stable_tag(remote_refs)
        if latest_sha == pinned_sha:
            return None

        current_version = check_releases.read_commit_version(root, name, url, path, pinned_sha)
        match = VERSION_BASE.fullmatch(current_version)
        if not match:
            raise ValueError(f"unsupported current version: {current_version}")
        current_base = match[1]
        current_is_prerelease = current_version != current_base

        if version_key(latest_version) < version_key(current_base):
            return None
        if version_key(latest_version) == version_key(current_base) and not current_is_prerelease:
            raise ValueError(f"tag v{latest_version} moved to {latest_sha}, expected {pinned_sha}")

        candidate_version = check_releases.read_commit_version(root, name, url, path, latest_sha)
        if candidate_version != latest_version:
            raise ValueError(f"package version {candidate_version} does not match tag v{latest_version}")
        check_releases.verify_tag(remote_refs, f"refs/tags/v{latest_version}", latest_sha)
        return latest_version, latest_sha


def update_catalog(path=None, apply=False):
    catalog_path = path or CATALOG
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    entries = check_releases.validate_catalog(catalog)

    changed = False
    for entry in entries:
        name = entry["name"]
        try:
            result = find_update(entry)
        except (OSError, KeyError, TypeError, ValueError, subprocess.TimeoutExpired) as exc:
            print(f"::warning::{name}: skipped ({exc})")
            continue
        if result is None:
            print(f"{name}: no newer stable release")
            continue
        version, sha = result
        entry["source"]["sha"] = sha
        changed = True
        print(f"{name}: {'updated to' if apply else 'can update to'} v{version} ({sha})")

    if apply and changed:
        check_releases.validate_catalog(catalog)
        catalog_path.write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write verified updates to the catalog; default is read-only.",
    )
    args = parser.parse_args()
    try:
        update_catalog(apply=args.apply)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(f"FAIL catalog: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
