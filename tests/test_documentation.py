from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
EXEMPT_NAMES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "SKILL.md"}
EXEMPT_DIRS = {".agents", ".claude"}
GITHUB_TEMPLATES = {"ISSUE_TEMPLATE", "PULL_REQUEST_TEMPLATE", "instructions"}
GITHUB_INSTRUCTIONS = {"PULL_REQUEST_TEMPLATE.md", "copilot-instructions.md"}
DESTINATION = r"(?:<([^>\n]+)>|([^\s)]+))"
LINKS = re.compile(r"\]\(" + DESTINATION + r"|^ {0,3}\[[^\]\n]+\]:[ \t]*" + DESTINATION, re.M)
CODE = re.compile(r"^```[^\n]*\n.*?^```[ \t]*$|`[^`\n]*`", re.M | re.S)


class DocumentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        files = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT,
            encoding="utf-8",
        )
        cls.paths = {
            PurePosixPath(name) for name in files.split("\0")
            if name and (ROOT / name).is_file()
        }
        cls.directories = {parent for path in cls.paths for parent in path.parents}
        cls.documents = {
            path: (ROOT / path).read_text(encoding="utf-8")
            for path in sorted(cls.paths) if path.suffix == ".md"
        }

    def translation(self, path):
        if path.name in EXEMPT_NAMES or EXEMPT_DIRS.intersection(path.parts[:-1]):
            return None
        if path.parts[0] == ".github" and (
            path.parts[1] in GITHUB_TEMPLATES or path.parts[1] in GITHUB_INSTRUCTIONS
        ):
            return None
        if path.name.endswith(".en.md"):
            return path.with_name(path.name.removesuffix(".en.md") + ".md")
        return path.with_suffix(".en.md")

    def test_bilingual_pairs_link_to_each_other_at_the_top(self):
        for path, content in self.documents.items():
            translation = self.translation(path)
            if translation is None:
                continue
            with self.subTest(document=path):
                self.assertIn(translation, self.documents)
                label = "简体中文" if path.name.endswith(".en.md") else "English"
                top_lines = [line.strip() for line in content.splitlines() if line.strip()][:2]
                self.assertIn(f"[{label}]({translation.name})", top_lines)

    def test_relative_links_exist_and_match_document_language(self):
        for path, content in self.documents.items():
            for match in LINKS.finditer(CODE.sub("", content)):
                destination = next(group for group in match.groups() if group is not None)
                url = urlsplit(destination)
                if url.scheme or url.netloc or not url.path:
                    continue
                target = PurePosixPath(posixpath.normpath(path.parent / unquote(url.path)))
                with self.subTest(document=path, link=destination):
                    self.assertTrue(
                        target in self.paths or target in self.directories,
                        f"relative link points to missing path {target}",
                    )
                    translation = self.translation(path)
                    if translation and target != translation and target.suffix == ".md":
                        self.assertEqual(path.name.endswith(".en.md"), target.name.endswith(".en.md"))
