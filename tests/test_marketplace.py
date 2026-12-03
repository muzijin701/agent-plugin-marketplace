import json
import unittest

from scripts.check_releases import CATALOG, catalog_entries, package_version, verify_tag


NAME = "test-plugin"
VERSION = "1.2.3"
SHA = "a" * 40
OTHER = "b" * 40
TAG = f"refs/tags/v{VERSION}"
SKILL = f"skills/{NAME}/SKILL.md"
PROJECT = f"skills/{NAME}/pyproject.toml"


class MarketplaceTests(unittest.TestCase):
    def test_release_sources_are_unique_and_pinned(self):
        self.assertTrue(catalog_entries())

    def test_public_readmes_document_native_marketplace_commands(self):
        commands = (
            ("codex", "add", "<plugin-name>@agent-plugin-marketplace"),
            ("claude", "install", "<plugin-name>@agent-plugin-marketplace"),
            ("copilot", "install", "<plugin-name>@agent-plugin-marketplace"),
            ("grok", "install", "<plugin-name>"),
        )
        for file in ("README.md", "README.en.md"):
            readme = (CATALOG.parents[1] / file).read_text(encoding="utf-8")
            for cli, action, plugin in commands:
                with self.subTest(file=file, cli=cli):
                    self.assertIn(f"`{cli} plugin marketplace add muzijin701/agent-plugin-marketplace`", readme)
                    self.assertIn(f"`{cli} plugin {action} {plugin}`", readme)

    def setUp(self):
        manifest = json.dumps({"name": NAME, "version": VERSION})
        self.files = {
            "plugin.json": manifest,
            ".claude-plugin/plugin.json": manifest,
            SKILL: f"---\nname: {NAME}\n---\n\n# Test Skill\n",
            PROJECT: f'[project]\nversion = "{VERSION}"\n',
        }

    def test_package_version_accepts_matching_metadata(self):
        self.assertEqual(package_version(NAME, self.files.__getitem__), VERSION)

    def test_rejects_inconsistent_metadata(self):
        for file, value in (
            ("plugin.json", '{"name":"wrong","version":"1.2.3"}'),
            (".claude-plugin/plugin.json", '{"name":"test-plugin","version":"1.2.4"}'),
            (SKILL, "---\nname: wrong\n---\n"),
            (PROJECT, '[project]\nversion = "1.2.4"\n'),
        ):
            with self.subTest(file=file), self.assertRaises(ValueError):
                files = {**self.files, file: value}
                package_version(NAME, files.__getitem__)

    def test_rejects_missing_package_skill(self):
        del self.files[SKILL]
        with self.assertRaises(KeyError):
            package_version(NAME, self.files.__getitem__)

    def test_accepts_lightweight_and_annotated_tags(self):
        verify_tag(f"{SHA}\t{TAG}\n", TAG, SHA)
        verify_tag(f"{OTHER}\t{TAG}\n{SHA}\t{TAG}^{{}}\n", TAG, SHA)

    def test_rejects_missing_and_mismatched_tags(self):
        for refs in ("", f"{OTHER}\t{TAG}\n", f"{SHA}\t{TAG}\n{OTHER}\t{TAG}^{{}}\n"):
            with self.subTest(refs=refs), self.assertRaises(ValueError):
                verify_tag(refs, TAG, SHA)
