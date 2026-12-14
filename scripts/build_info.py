#!/usr/bin/env python3
"""Write `build-info.json` and a SHA-256 manifest into the built site.

`build-info.json` records both source commits and the AutoBot-AI `docs/` tree SHA.
The scheduled workflow fetches the one served live and skips the build when nothing
it was built from has changed, so its keys are a contract with `pages.yml`.

The manifest lists every published file under the site root (paths relative to it,
so `AutoBot-AI/index.html` and `robots.txt`) except itself and `build-info.json`,
which cannot contain their own hash. The URL verification fetches each listed path
and compares the SHA-256.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

INFO_NAME = "build-info.json"
MANIFEST_NAME = "manifest.sha256"
SELF_FILES = {INFO_NAME, MANIFEST_NAME}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def manifest_lines(site: Path, out_dir: Path) -> list[str]:
    """`<sha256>  <path>` for every file, sorted; the two generated files excluded."""
    skip = {out_dir / name for name in SELF_FILES}
    files = sorted(p for p in site.rglob("*") if p.is_file() and p not in skip)
    return [f"{sha256_file(p)}  {p.relative_to(site).as_posix()}" for p in files]


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, required=True, help="built site root (_site)")
    parser.add_argument("--out-dir", type=Path, required=True, help="where the two files go")
    parser.add_argument("--site-commit", required=True)
    parser.add_argument("--autobot-commit", required=True)
    parser.add_argument("--autobot-docs-tree", required=True)
    parser.add_argument("--autobot-ref", required=True)
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    lines = manifest_lines(args.site, args.out_dir)
    (args.out_dir / MANIFEST_NAME).write_text("\n".join(lines) + "\n", encoding="utf-8")
    info = {
        "site_commit": args.site_commit,
        "autobot_ai_commit": args.autobot_commit,
        "autobot_ai_docs_tree": args.autobot_docs_tree,
        "autobot_ai_ref": args.autobot_ref,
        "manifest": MANIFEST_NAME,
        "manifest_files": len(lines),
    }
    (args.out_dir / INFO_NAME).write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {INFO_NAME} and {MANIFEST_NAME} ({len(lines)} files)")
    return 0 if lines else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
