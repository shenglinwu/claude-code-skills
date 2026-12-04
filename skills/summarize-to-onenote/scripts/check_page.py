#!/usr/bin/env python3
"""Check a saved OneNote page against the font and spacing rules.

Usage: check_page.py <saved.html>
Exit code 0 when every rule holds, 1 otherwise.
"""
import collections
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import CJK, CJK_FONT, HEADING_MARGIN, LATIN  # noqa: E402


def margins(style):
    t = re.search(r"margin-top:(\d+(?:\.\d+)?)pt", style)
    b = re.search(r"margin-bottom:(\d+(?:\.\d+)?)pt", style)
    return (float(t.group(1)) if t else None, float(b.group(1)) if b else None)


def main():
    s = open(sys.argv[1], encoding="utf-8").read()
    problems = []
    counts = collections.Counter()

    for style, text in re.findall(r'<(?:span|a)\b[^>]*style="([^"]*)"[^>]*>([^<]*)<', s):
        m = re.search(r"font-family:([^;\"]*)", style)
        font = m.group(1).strip().strip("'") if m else "none"
        has_cjk = bool(CJK.search(text))
        if "Maple Mono" in font:
            counts["code"] += 1
        elif has_cjk:
            counts["chinese"] += 1
            if font != CJK_FONT:
                problems.append(f"Chinese text in {font}: {text[:30]!r}")
        elif text.strip():
            counts["latin"] += 1
            if font != LATIN:
                problems.append(f"non-Chinese text in {font}: {text[:30]!r}")

    for tag, style in re.findall(r'<(p|li|td)\b[^>]*?style="([^"]*)"', s):
        counts[tag] += 1
        top, bottom = margins(style)
        if top is None or bottom is None or top < 3 or bottom < 3:
            problems.append(f"<{tag}> spacing {top}/{bottom} pt, need at least 3/3")
    for tag in re.findall(r"<(p|li|td)>", s):
        problems.append(f"<{tag}> has no style (no spacing)")

    for tag, style in re.findall(r'<(h[1-4])\b[^>]*?style="([^"]*)"', s):
        counts[tag] += 1
        want = HEADING_MARGIN[tag]
        if margins(style) != want:
            problems.append(f"<{tag}> spacing {margins(style)}, need {want[0]}/{want[1]} pt")

    print("checked:", dict(counts))
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems[:50]:
            print("  -", p)
        sys.exit(1)
    print("all rules hold")


if __name__ == "__main__":
    main()
