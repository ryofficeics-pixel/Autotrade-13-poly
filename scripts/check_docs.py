#!/usr/bin/env python3
"""Docs checker: relative links, anchors, placeholder markers, required files.
Usage: python scripts/check_docs.py   (exit 1 on any problem)"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = [
    "README.md", "CLAUDE.md", "AGENTS.md", "CHANGELOG.md",
    *[f"docs/{n}.md" for n in (
        "00-START-HERE", "PROJECT-VISION", "REQUIREMENTS", "ARCHITECTURE", "DATA-FLOW",
        "DATABASE-SCHEMA", "API-INTEGRATION", "MARKET-INTELLIGENCE", "PROBABILITY-ENGINE",
        "STRATEGY-ENGINE", "RISK-MANAGEMENT", "PAPER-TRADING", "LIVE-EXECUTION",
        "CAPITAL-ALLOCATION", "PERFORMANCE-ANALYTICS", "AI-GOVERNANCE", "SECURITY", "TESTING",
        "DEPLOYMENT", "CONFIGURATION", "DECISIONS", "ROADMAP", "KNOWN-LIMITATIONS",
        "UPSTREAM-AUDIT", "STATUS")],
    *[f"research/{n}.md" for n in (
        "REPOSITORIES", "POLYMARKET-API", "EXECUTION-RESEARCH", "PROBABILITY-MODELS",
        "STRATEGY-RESEARCH", "AUTOTRADE-12-LESSONS")],
]
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"```.*?```", re.S)
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME|lorem ipsum)\b", re.I)


def slug(heading: str) -> str:
    s = re.sub(r"[`*_]", "", heading.strip().lower())
    s = re.sub(r"[^\w\- ]", "", s, flags=re.U)
    return s.replace(" ", "-")


def anchors(path: Path) -> set[str]:
    text = FENCE.sub("", path.read_text(encoding="utf-8"))
    return {slug(m.group(1)) for m in re.finditer(r"^#{1,6}\s+(.*)$", text, re.M)}


def main() -> int:
    errors: list[str] = []
    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            errors.append(f"missing required file: {rel}")
    md_files = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts]
    for p in md_files:
        text = p.read_text(encoding="utf-8")
        body = FENCE.sub("", text)
        for m in PLACEHOLDER.finditer(body):
            errors.append(f"{p.relative_to(ROOT)}: placeholder marker '{m.group(0)}'")
        if len(body.strip()) < 200 and p.name != "CLAUDE.md":
            errors.append(f"{p.relative_to(ROOT)}: suspiciously short")
        for m in LINK.finditer(body):
            target = m.group(1)
            if re.match(r"^(https?:|mailto:)", target):
                continue
            path_part, _, frag = target.partition("#")
            dest = (p.parent / path_part).resolve() if path_part else p
            if not dest.exists():
                errors.append(f"{p.relative_to(ROOT)}: broken link -> {target}")
            elif frag and dest.suffix == ".md" and slug(frag) not in anchors(dest):
                errors.append(f"{p.relative_to(ROOT)}: missing anchor -> {target}")
    for e in errors:
        print(e)
    print(f"checked {len(md_files)} markdown files; {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
