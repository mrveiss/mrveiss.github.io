#!/usr/bin/env python3
"""Fail when the docs build would enable `jekyll-optional-front-matter`.

Without that plugin Jekyll renders only Markdown that carries YAML front matter and
copies every other file verbatim, so 649 `.md` files keep their `.md` URLs. With it,
those files would be rendered to `.html` and the published URL set would change
(mrveiss.github.io#15, plan section 1.5). A static check on config and Gemfile is
used because the plugin could also arrive through a transitive gem or the theme.
"""
from __future__ import annotations

import sys
from pathlib import Path

NEEDLE = "optional-front-matter"
ROOT = Path(__file__).resolve().parent.parent
OWN_FILES = ("_config.yml", "docs-build/Gemfile", "docs-build/Gemfile.lock")


def offending_lines(path: Path) -> list[str]:
    """Non-comment lines of `path` that name the plugin."""
    hits = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if NEEDLE in line and not line.lstrip().startswith("#"):
            hits.append(f"{path}:{number}: {line.strip()}")
    return hits


def main(extra: list[str]) -> int:
    """`extra` are files that must exist (the checked-out docs config); own files may not."""
    required = [ROOT / OWN_FILES[0]] + [Path(p) for p in extra]
    optional = [ROOT / name for name in OWN_FILES[1:]]
    missing = [p for p in required if not p.exists()]
    if missing:
        print(f"COULD NOT CHECK: missing {', '.join(map(str, missing))}")
        return 3
    checked = required + [p for p in optional if p.exists()]
    hits = [h for p in checked for h in offending_lines(p)]
    for hit in hits:
        print(f"::error title=optional front matter enabled::{hit}")
    if hits:
        return 1
    print(f"OK: {NEEDLE} is not enabled in {len(checked)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
