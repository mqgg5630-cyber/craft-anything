#!/usr/bin/env python3
from pathlib import Path
import re, sys

root = Path(__file__).resolve().parents[1]
skill = (root / "SKILL.md").read_text(encoding="utf-8")

errors = []
if not skill.startswith("---\n"):
    errors.append("SKILL.md must start with YAML frontmatter")
if "name: geying-character" not in skill:
    errors.append("missing skill name")
if "description:" not in skill:
    errors.append("missing description")
for required in ["index.html", "README.md", "LICENSE", "CNAME", "assets/styles.css", "assets/app.js"]:
    if not (root / required).exists():
        errors.append(f"missing {required}")

if errors:
    print("\n".join("ERROR: " + e for e in errors))
    sys.exit(1)

print("OK: geying-character skill and website structure look valid")
