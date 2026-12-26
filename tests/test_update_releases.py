"""Offline tests for the marketplace release updater; no network or Git changes."""

import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import check_releases, update_releases


OLD_SHA = "1" * 40
NEW_SHA = "2" * 40
TAG_OBJ_SHA = "3" * 40
OTHER_SHA = "4" * 40
SECOND_OLD_SHA = "5" * 40
SECOND_NEW_SHA = "6" * 40


def make_catalog(*entries):
    return {
        "name": "agent-plugin-marketplace",
        "description": "Test catalog",
        "owner": {"name": "muzijin701"},
        "plugins": list(entries),
    }


def make_entry(name, sha, repo=None, path="plugin"):
    return {
        "name": name,
        "description": f"Description for {name}",
        "source": {
            "source": "git-subdir",
            "url": repo or f"https://github.com/example/{name}.git",
            "path": path,
            "sha": sha,
        },
    }


class LatestStableTagTests(unittest.TestCase):
    def test_selects_highest_stable_version_across_lightweight_and_annotated_tags(self):
        refs = "\n".join([
            f"{OLD_SHA}\trefs/tags/v0.9.0",
            f"{TAG_OBJ_SHA}\trefs/tags/v1.10.0",
            f"{NEW_SHA}\trefs/tags/v1.10.0^{{}}",
            f"{OTHER_SHA}\trefs/tags/v1.2.0",
            f"{OTHER_SHA}\trefs/tags/v2.0.0-rc.1",
            f"{OTHER_SHA}\trefs/tags/v2.0.0-beta.2^{{}}",
            f"{OTHER_SHA}\trefs/tags/release-3.0.0",
        ])
        self.assertEqual(update_releases.latest_stable_tag(refs), ("1.10.0", NEW_SHA))

    def test_rejects_missing_stable_tags(self):
        refs = f"{OTHER_SHA}\trefs/tags/v1.0.0-rc.1\n"
        with self.assertRaisesRegex(ValueError, "no stable vX.Y.Z tags"):
            update_releases.latest_stable_tag(refs)


class FindUpdateTests(unittest.TestCase):
    def run_find(self, entry, remote_refs, versions_by_sha):
        def fake_git(_root, *args):
            if args[0] == "init":
                return ""
            if args[0] == "ls-remote":
                return remote_refs
            raise AssertionError(f"unexpected git call: {args}")

        def fake_read_version(_root, _name, _url, _path, sha):
            value = versions_by_sha[sha]
            if isinstance(value, Exception):
                raise value
            return value

        with (
            patch.object(check_releases, "git", side_effect=fake_git),
            patch.object(check_releases, "read_commit_version", side_effect=fake_read_version),
        ):
            return update_releases.find_update(entry)

    def test_updates_to_newer_stable_release_including_major_bump(self):
        entry = make_entry("demo-plugin", OLD_SHA)
        refs = "\n".join([
            f"{OLD_SHA}\trefs/tags/v1.1.0",
            f"{TAG_OBJ_SHA}\trefs/tags/v2.0.0",
            f"{NEW_SHA}\trefs/tags/v2.0.0^{{}}",
            f"{OTHER_SHA}\trefs/tags/v2.1.0-rc.1",
        ])
        result = self.run_find(entry, refs, {OLD_SHA: "1.1.0", NEW_SHA: "2.0.0"})
        self.assertEqual(result, ("2.0.0", NEW_SHA))

    def test_skips_when_already_at_latest_stable_tag(self):
        entry = make_entry("demo-plugin", OLD_SHA)
        refs = f"{OLD_SHA}\trefs/tags/v1.1.0\n{OTHER_SHA}\trefs/tags/v1.2.0-beta.1\n"
        with (
            patch.object(check_releases, "git", side_effect=["", refs]),
            patch.object(check_releases, "read_commit_version") as read_ver,
        ):
            self.assertIsNone(update_releases.find_update(entry))
            read_ver.assert_not_called()

    def test_refuses_downgrade_when_highest_tag_is_older(self):
        entry = make_entry("demo-plugin", OLD_SHA)
        refs = f"{OTHER_SHA}\trefs/tags/v1.0.0\n"
        self.assertIsNone(self.run_find(entry, refs, {OLD_SHA: "1.1.0"}))

    def test_rejects_same_version_tag_pointing_to_different_sha(self):
        entry = make_entry("demo-plugin", OLD_SHA)
        refs = f"{NEW_SHA}\trefs/tags/v1.1.0\n"
        with self.assertRaisesRegex(ValueError, "tag v1.1.0 moved"):
            self.run_find(entry, refs, {OLD_SHA: "1.1.0"})

    def test_upgrades_from_prerelease_pin_to_matching_stable_release(self):
        entry = make_entry("demo-plugin", OLD_SHA)
        refs = f"{NEW_SHA}\trefs/tags/v1.1.0\n"
        result = self.run_find(entry, refs, {OLD_SHA: "1.1.0-rc.1", NEW_SHA: "1.1.0"})
        self.assertEqual(result, ("1.1.0", NEW_SHA))

    def test_does_not_fall_back_when_highest_stable_tag_fails_package_check(self):
        entry = make_entry("demo-plugin", OLD_SHA)
        refs = "\n".join([
            f"{OLD_SHA}\trefs/tags/v1.1.0",
            f"{OTHER_SHA}\trefs/tags/v1.2.0",
            f"{NEW_SHA}\trefs/tags/v1.2.1",
        ])
        with self.assertRaisesRegex(ValueError, "does not match tag v1.2.1"):
            self.run_find(entry, refs, {OLD_SHA: "1.1.0", NEW_SHA: "1.2.0"})


class UpdateCatalogCliTests(unittest.TestCase):
    def test_read_only_vs_apply_and_single_plugin_failure_isolation(self):
        catalog = make_catalog(
            make_entry("good-plugin", OLD_SHA, path="plugin"),
            make_entry("broken-plugin", SECOND_OLD_SHA, path="plugin/broken"),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "marketplace.json"
            original = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
            path.write_text(original, encoding="utf-8")

            def fake_find(entry):
                if entry["name"] == "good-plugin":
                    return ("1.2.0", NEW_SHA)
                raise ValueError("package version 1.0.0 does not match tag v1.1.0")

            with (
                patch.object(update_releases, "CATALOG", path),
                patch.object(update_releases, "find_update", side_effect=fake_find),
                patch("sys.stdout", new_callable=io.StringIO) as out,
            ):
                with patch("sys.argv", ["update_releases.py"]):
                    self.assertEqual(update_releases.main(), 0)
                self.assertEqual(path.read_text(encoding="utf-8"), original)
                self.assertIn("good-plugin: can update to v1.2.0", out.getvalue())
                self.assertIn("::warning::broken-plugin: skipped", out.getvalue())

            with (
                patch.object(update_releases, "CATALOG", path),
                patch.object(update_releases, "find_update", side_effect=fake_find),
                patch("sys.stdout", new_callable=io.StringIO) as out,
            ):
                with patch("sys.argv", ["update_releases.py", "--apply"]):
                    self.assertEqual(update_releases.main(), 0)
                updated = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(updated["plugins"][0]["source"]["sha"], NEW_SHA)
                self.assertEqual(updated["plugins"][0]["source"]["url"], "https://github.com/example/good-plugin.git")
                self.assertEqual(updated["plugins"][0]["source"]["path"], "plugin")
                self.assertEqual(updated["plugins"][1]["source"]["sha"], SECOND_OLD_SHA)
                self.assertIn("good-plugin: updated to v1.2.0", out.getvalue())


if __name__ == "__main__":
    unittest.main()
