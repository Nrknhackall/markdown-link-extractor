"""Extract inline Markdown links and images with source line numbers."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

# Deliberately scoped to single-line inline references; reference-style links and
# nested bracket syntax require a full Markdown parser and are left untouched.
PATTERN = re.compile(r"(?P<image>!)?\[(?P<label>[^\]\n]*)\]\((?P<target><[^>\n]*>|[^)\s]+)(?:\s+(?P<quote>['\"])(?P<title>.*?)(?P=quote))?\)")

def extract(text: str) -> list[dict[str, object]]:
    items = []
    for line_no, line in enumerate(text.splitlines(), 1):
        for match in PATTERN.finditer(line):
            target = match.group("target")
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            items.append({"line": line_no, "type": "image" if match.group("image") else "link",
                          "label": match.group("label"), "target": target, "title": match.group("title")})
    return items

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract inline Markdown links and images without modifying the source.")
    parser.add_argument("input", type=Path)
    args = parser.parse_args(argv)
    try:
        source = args.input.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    records = extract(source)
    print(json.dumps({"file": str(args.input), "count": len(records), "links": records}, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
