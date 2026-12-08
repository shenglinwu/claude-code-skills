#!/usr/bin/env python3
"""Check a saved OneNote page against the font, spacing and table rules.

Usage: check_page.py <saved.html> [<sent.html>]

<sent.html> is the styled file that was sent to OneNote (onenote.html). When
given, every code run in it must still be in the code font on the saved page.
Exit code 0 when every rule holds, 1 otherwise.
"""
import collections
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import CJK, CJK_FONT, HEADING_MARGIN, LATIN  # noqa: E402

RUN = re.compile(r'<(?:span|a)\b[^>]*style="([^"]*)"[^>]*>([^<]*)<')


def margins(style):
    t = re.search(r"margin-top:(\d+(?:\.\d+)?)pt", style)
    b = re.search(r"margin-bottom:(\d+(?:\.\d+)?)pt", style)
    return (float(t.group(1)) if t else None, float(b.group(1)) if b else None)


def norm(text):
    return " ".join(html.unescape(text).split())


def code_texts(s):
    """Texts of the code runs (Maple Mono spans and <pre> lines) in a page."""
    out = []
    for style, text in RUN.findall(s):
        if "Maple Mono" in style and norm(text):
            out.append(norm(text))
    for block in re.findall(r"<pre\b[^>]*>(.*?)</pre>", s, flags=re.S):
        for line in re.sub(r"<[^>]+>", "\n", block).splitlines():
            if norm(line):
                out.append(norm(line))
    return out


def main():
    s = open(sys.argv[1], encoding="utf-8").read()
    problems = []
    counts = collections.Counter()

    for style, text in RUN.findall(s):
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

    # Code that lost its font: compare with the file that was sent.
    if len(sys.argv) > 2:
        sent = open(sys.argv[2], encoding="utf-8").read()
        saved_code = code_texts(s)
        for text in code_texts(sent):
            if not any(text in got for got in saved_code):
                problems.append(f"code lost its font: {text[:40]!r}")

    for m in re.finditer(r"<(p|li|td)\b([^>]*)>", s):
        tag, attrs = m.groups()
        st = re.search(r'style="([^"]*)"', attrs)
        if st:
            counts[tag] += 1
            top, bottom = margins(st.group(1))
            if top is None or bottom is None or top < 3 or bottom < 3:
                problems.append(f"<{tag}> spacing {top}/{bottom} pt, need at least 3/3")
        elif tag == "li" and re.match(r'\s*<p\b[^>]*style="[^"]*margin-top', s[m.end():]):
            # An item that holds a sub-list: OneNote always moves its spacing
            # to an inner <p>, which is checked as a <p>.
            counts["li (spacing on inner p)"] += 1
        else:
            problems.append(f"<{tag}> has no style (no spacing)")

    for tag, style in re.findall(r'<(h[1-4])\b[^>]*?style="([^"]*)"', s):
        counts[tag] += 1
        want = HEADING_MARGIN[tag]
        if margins(style) != want:
            problems.append(f"<{tag}> spacing {margins(style)}, need {want[0]}/{want[1]} pt")

    for attrs in re.findall(r"<table\b([^>]*)>", s):
        counts["table"] += 1
        if not re.search(r'style="[^"]*border:\s*1px', attrs):
            problems.append('table lines are hidden (border:0px), need border="1"')

    print("checked:", dict(counts))
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems[:50]:
            print("  -", p)
        sys.exit(1)
    print("all rules hold")


if __name__ == "__main__":
    main()
