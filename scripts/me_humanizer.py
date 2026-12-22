#!/usr/bin/env python3
"""Offline, conservative English editing helper; Python 3.9+."""
import argparse
import json
import re
import sys

RULES = (
    ("in order to", "to", "wordiness"),
    ("at this point in time", "now", "wordiness"),
    ("due to the fact that", "because", "wordiness"),
    ("in the event that", "if", "wordiness"),
    ("a total of", "", "possible redundancy"),
    ("it is important to note that", "", "possible filler"),
    ("plays a pivotal role", "", "consider a precise claim"),
    ("in today's fast-paced world", "", "consider a specific context"),
)
# Skip structured lines, fenced blocks, and inline protected spans.
# A single quote inside a word (such as don't) does not end a quotation.
PROTECTED = re.compile(
    r'(`[^`]*`|https?://\S+|\[[^\]]*\](?:\([^)]*\)|\[[^\]]*\])|"[^"]*"|“[^”]*”'
    r'|‘(?:[^’‘]|(?<=\w)’(?=\w))*’(?!\w)'
    r'|(?<!\w)\x27(?:[^\x27]|(?<=\w)\x27(?=\w))*\x27(?!\w))'
)
STRUCTURED = re.compile(r'^\s*(?:[#>|]|[-*+]\s|\d+\.\s|\[|<|~~~|```)')

def review(text, fix=False):
    findings, output, fence = [], [], None
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        stripped = line.lstrip()
        marker = stripped[:3]
        if marker in ("```", "~~~"):
            fence = None if fence == marker else (fence or marker)
            output.append(line)
            continue
        if fence or line.startswith(("    ", "\t")) or STRUCTURED.match(line):
            output.append(line)
            continue
        parts = PROTECTED.split(line)
        for i in range(0, len(parts), 2):
            chunk = parts[i]
            # Match both spellings without changing the author's punctuation.
            searchable = chunk.replace("’", "'")
            for phrase, replacement, reason in RULES:
                if re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", searchable, re.I):
                    findings.append({"line": number, "phrase": phrase, "reason": reason, "suggestion": replacement or None})
            # Only apply mechanical cleanup; wording suggestions need context.
            if fix:
                chunk = re.sub(r"(?<=\S) {2,}(?=\S)", " ", chunk)
                chunk = re.sub(r"(?<=\w) +([,;])(?=\s|$)", r"\1", chunk)
            parts[i] = chunk
        output.append("".join(parts))
    return "".join(output), findings

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="JSON findings, no edits (default)")
    mode.add_argument("--fix", action="store_true", help="mechanical whitespace and punctuation edits only")
    args = parser.parse_args()
    result, findings = review(sys.stdin.read(), args.fix)
    if args.fix:
        sys.stdout.write(result)
    else:
        print(json.dumps(findings, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
