"""Check published plugin packages without installing or executing them."""

import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import tomllib


CATALOG = Path(__file__).resolve().parents[1] / ".claude-plugin/marketplace.json"
SLUG = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
VERSION = r"\d+\.\d+\.\d+(?:-[0-9A-Za-z]+(?:[.-][0-9A-Za-z]+)*)?"
HTTPS_REPO = r"https://[A-Za-z0-9][A-Za-z0-9.-]*(?::[0-9]+)?(?:/[A-Za-z0-9_-][A-Za-z0-9_.-]*)+\.git"


def validate_catalog(catalog):
    entries = catalog["plugins"]
    if catalog["name"] != "agent-plugin-marketplace" or not entries:
        raise ValueError("unexpected market name or empty catalog")
    names = set()
    for entry in entries:
        name, source = entry["name"], entry["source"]
        if not re.fullmatch(SLUG, name) or name in names:
            raise ValueError(f"invalid or duplicate plugin name: {name}")
        names.add(name)
        if source["source"] != "git-subdir" or not re.fullmatch(HTTPS_REPO, source["url"]):
            raise ValueError(f"{name}: expected a public HTTPS Git repository ending in .git")
        if not re.fullmatch(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*", source["path"]):
            raise ValueError(f"{name}: expected a relative package path")
        if not re.fullmatch(r"[a-f0-9]{40}", source["sha"]):
            raise ValueError(f"{name}: expected a full commit SHA")
    return entries


def catalog_entries(path=None):
    catalog = json.loads((path or CATALOG).read_text(encoding="utf-8"))
    return validate_catalog(catalog)


def package_version(name, read_file):
    portable = json.loads(read_file("plugin.json"))
    claude = json.loads(read_file(".claude-plugin/plugin.json"))
    version = portable.get("version")
    if not isinstance(version, str) or not re.fullmatch(VERSION, version):
        raise ValueError("invalid plugin version")
    if any(manifest.get("name") != name or manifest.get("version") != version
           for manifest in (portable, claude)):
        raise ValueError("plugin names or versions disagree with the catalog and portable manifest")

    skill = f"skills/{name}"
    header = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", read_file(f"{skill}/SKILL.md"), re.S)
    if not header or not re.search(rf"^name:[ \t]+{re.escape(name)}[ \t]*\r?$", header[1], re.M):
        raise ValueError("Skill front matter is missing its matching name")
    runtime = tomllib.loads(read_file(f"{skill}/pyproject.toml"))
    if runtime["project"].get("version") != version:
        raise ValueError("Skill runtime version differs from the plugin manifest")
    return version


def verify_tag(remote_refs, tag, sha):
    refs = dict((ref, obj) for obj, ref in (line.split() for line in remote_refs.splitlines()))
    if refs.get(f"{tag}^{{}}", refs.get(tag)) != sha:
        raise ValueError(f"{tag} is missing or does not point to {sha}")


def git(root, *args):
    result = subprocess.run(
        ["git", "-c", "credential.helper=", "-c", "protocol.allow=never",
         "-c", "protocol.https.allow=always", *args],
        cwd=root, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8",
        errors="replace", timeout=90,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout


def read_commit_version(root, name, url, path, sha):
    git(root, "fetch", "--depth=1", "--no-tags", "--no-recurse-submodules", "--quiet", url, sha)
    if git(root, "cat-file", "-t", sha).strip() != "commit":
        raise ValueError("pinned SHA is not a commit")

    def read_file(filename):
        return git(root, "show", f"{sha}:{path}/{filename}")

    return package_version(name, read_file)


def check_release(entry):
    name, source = entry["name"], entry["source"]
    url, path, sha = source["url"], source["path"], source["sha"]
    with TemporaryDirectory(prefix="agent-plugin-check-") as root:
        git(root, "init", "--bare", "--quiet", "--template=")
        version = read_commit_version(root, name, url, path, sha)
        tag = f"refs/tags/v{version}"
        verify_tag(git(root, "ls-remote", "--tags", url, tag, f"{tag}^{{}}"), tag, sha)
        return version


def main():
    try:
        entries = catalog_entries()
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(f"FAIL catalog: {error}")
        return 1

    status = 0
    for entry in entries:
        name = entry["name"]
        try:
            version = check_release(entry)
        except (OSError, KeyError, TypeError, ValueError, subprocess.TimeoutExpired) as error:
            print(f"FAIL {name}: {error}")
            status = 1
        else:
            print(f"OK {name} v{version} ({entry['source']['sha']})")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
