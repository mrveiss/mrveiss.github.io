#!/usr/bin/env python3
"""Tests for the scripts the pages workflow runs. No network."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_info as bi  # noqa: E402
import check_docs_config as cdc  # noqa: E402


class OptionalFrontMatterGuard(unittest.TestCase):
    def write(self, text: str) -> Path:
        path = Path(tempfile.mkdtemp()) / "conf.yml"
        path.write_text(text, encoding="utf-8")
        return path

    def test_enabled_plugin_is_found(self):
        path = self.write("plugins:\n  - jekyll-optional-front-matter\n")
        self.assertEqual(len(cdc.offending_lines(path)), 1)

    def test_gemfile_entry_is_found(self):
        path = self.write('gem "jekyll-optional-front-matter"\n')
        self.assertEqual(len(cdc.offending_lines(path)), 1)

    def test_comment_is_not_enabling(self):
        path = self.write("# never add jekyll-optional-front-matter\nplugins: []\n")
        self.assertEqual(cdc.offending_lines(path), [])

    def test_missing_required_file_is_could_not_check(self):
        self.assertEqual(cdc.main(["/nonexistent/_config.yml"]), 3)

    def test_failing_extra_config_fails(self):
        path = self.write("plugins:\n  - jekyll-optional-front-matter\n")
        self.assertEqual(cdc.main([str(path)]), 1)

    def test_this_repository_passes(self):
        self.assertEqual(cdc.main([]), 0)


class BuildInfo(unittest.TestCase):
    def test_manifest_hashes_every_file_except_its_own_outputs(self):
        site = Path(tempfile.mkdtemp())
        (site / "AutoBot-AI").mkdir()
        (site / "index.html").write_bytes(b"root")
        (site / "AutoBot-AI" / "a.md").write_bytes(b"docs")
        rc = bi.main(["--site", str(site), "--out-dir", str(site / "AutoBot-AI"),
                      "--site-commit", "s", "--autobot-commit", "c",
                      "--autobot-docs-tree", "t", "--autobot-ref", "main"])
        self.assertEqual(rc, 0)
        lines = (site / "AutoBot-AI" / bi.MANIFEST_NAME).read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines, [
            f"{hashlib.sha256(b'docs').hexdigest()}  AutoBot-AI/a.md",
            f"{hashlib.sha256(b'root').hexdigest()}  index.html",
        ])
        info = json.loads((site / "AutoBot-AI" / bi.INFO_NAME).read_text(encoding="utf-8"))
        self.assertEqual(info["autobot_ai_docs_tree"], "t")
        self.assertEqual(info["site_commit"], "s")


if __name__ == "__main__":
    unittest.main(verbosity=2)
