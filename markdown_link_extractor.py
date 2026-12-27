"""Extract inline Markdown links and images with source line numbers."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

# Deliberately scoped to single-line inline references; reference-style links and
# nested bracket labels require a full Markdown parser and are left untouched.
START = re.compile(r"(?P<image>!)?\[(?P<label>[^\]\n]*)\]\(")


def _destination(line: str, start: int) -> tuple[str, str | None, int] | None:
    if start < len(line) and line[start] == "<":
        end = line.find(">", start + 1)
        if end < 0:
            return None
        target = line[start + 1:end]
        position = end + 1
    else:
        chars: list[str] = []
        depth = 0
        position = start
        while position < len(line):
            char = line[position]
            if char == "\\" and position + 1 < len(line):
                chars.extend((char, line[position + 1]))
                position += 2
                continue
            if char == "(" :
                depth += 1
            elif char == ")":
                if depth == 0:
                    if not chars:
                        return None
                    return "".join(chars), None, position + 1
                depth -= 1
            elif char.isspace() and depth == 0:
                break
            chars.append(char)
            position += 1
        if depth or not chars:
            return None
        target = "".join(chars)

    while position < len(line) and line[position].isspace():
        position += 1
    if position >= len(line):
        return None
    if line[position] == ")":
        return target, None, position + 1
    if line[position] not in "'\"":
        return None
    quote = line[position]
    position += 1
    title: list[str] = []
    while position < len(line):
        char = line[position]
        if char == "\\" and position + 1 < len(line):
            title.extend((char, line[position + 1]))
            position += 2
            continue
        if char == quote:
            position += 1
            while position < len(line) and line[position].isspace():
                position += 1
            if position < len(line) and line[position] == ")":
                return target, "".join(title), position + 1
            return None
        title.append(char)
        position += 1
    return None

def extract(text: str) -> list[dict[str, object]]:
    items = []
    for line_no, line in enumerate(text.splitlines(), 1):
        for match in START.finditer(line):
            parsed = _destination(line, match.end())
            if parsed is None:
                continue
            target, title, _ = parsed
            items.append({"line": line_no, "type": "image" if match.group("image") else "link",
                          "label": match.group("label"), "target": target, "title": title})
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
