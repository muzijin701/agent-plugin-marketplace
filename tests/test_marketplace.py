import json
from pathlib import Path, PurePosixPath
import unittest
from urllib.parse import urlsplit


CATALOG = Path(__file__).resolve().parents[1] / ".claude-plugin/marketplace.json"


class MarketplaceTests(unittest.TestCase):
    def test_release_sources_are_unique_and_pinned(self):
        market = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.assertEqual(market["name"], "agent-plugin-marketplace")
        entries = market["plugins"]
        self.assertTrue(entries)
        names = set()
        for entry in entries:
            name = entry["name"]
            with self.subTest(plugin=name):
                self.assertRegex(name, r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
                self.assertNotIn(name, names)
                names.add(name)
                source = entry["source"]
                self.assertEqual(source["source"], "git-subdir")
                url = urlsplit(source["url"])
                self.assertEqual(url.scheme, "https")
                self.assertTrue(url.hostname and url.path.endswith(".git"))
                self.assertIsNone(url.username)
                path = PurePosixPath(source["path"])
                self.assertTrue(path.parts)
                self.assertFalse(path.is_absolute())
                self.assertNotIn("..", path.parts)
                self.assertRegex(source["sha"], r"^[a-f0-9]{40}$")
