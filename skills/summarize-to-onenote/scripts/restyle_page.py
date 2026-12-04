#!/usr/bin/env python3
"""Build OneNote replace commands that bring an existing page up to the rules.

Usage: restyle_page.py <page-with-ids.html> <cmds.json>

The input is the page content downloaded with ?includeIDs=true. The output is
a JSON list of {"target", "action": "replace", "content"} commands for
update-onenote-page-content. Only elements that change are included. Text
and the user's own edits stay; only fonts and spacing change.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import HEADING_MARGIN, split_cjk  # noqa: E402

RUN = re.compile(r'<(span|a)((?: (?!style=)[a-z-]+="[^"]*")*) style="([^"]*)">([^<]*)</\1>')


def set_font(style, font):
    if "font-family:" in style:
        return re.sub(r"font-family:[^;\"]*", "font-family:" + font, style)
    return "font-family:" + font + (";" + style if style else "")


def fix_runs(block):
    def sub(m):
        tag, attrs, style, text = m.groups()
        if "Maple Mono" in style:
            return m.group(0)
        out = []
        for font, piece in split_cjk(text):
            out.append(f'<{tag}{attrs} style="{set_font(style, font)}">{piece}</{tag}>')
        return "".join(out)

    new = RUN.sub(sub, block)
    prev = None
    while prev != new:  # merge neighbours with the same style
        prev = new
        new = re.sub(r'<span style="([^"]*)">([^<]*)</span><span style="\1">([^<]*)</span>',
                     r'<span style="\1">\2\3</span>', new)
    return new


def set_margins(tag_html, top, bottom):
    """Set margin-top/bottom in the first opening tag of tag_html."""
    m = re.match(r"<[a-z0-9]+\b[^>]*>", tag_html)
    open_tag = m.group(0)
    sm = re.search(r'style="([^"]*)"', open_tag)
    style = sm.group(1) if sm else ""
    style = re.sub(r";?margin-(?:top|bottom):[^;]*", "", style).strip(";")
    style = (style + ";" if style else "") + f"margin-top:{top}pt;margin-bottom:{bottom}pt"
    if sm:
        new_open = open_tag[:sm.start()] + f'style="{style}"' + open_tag[sm.end():]
    else:
        new_open = open_tag[:-1].rstrip("/").rstrip() + f' style="{style}">'
    return new_open + tag_html[m.end():]


def fix_spacing(block, tag):
    if tag in HEADING_MARGIN:
        top, bottom = HEADING_MARGIN[tag]
        return set_margins(block, top, bottom)

    def para(m):
        t = m.group(0)
        st = re.search(r'style="([^"]*)"', t)
        st = st.group(1) if st else ""
        tm = re.search(r"margin-top:(\d+(?:\.\d+)?)pt", st)
        bm = re.search(r"margin-bottom:(\d+(?:\.\d+)?)pt", st)
        top = max(3, float(tm.group(1)) if tm else 0)
        bottom = max(3, float(bm.group(1)) if bm else 0)
        return set_margins(t, f"{top:g}", f"{bottom:g}")

    return re.sub(r"<(?:p|li|td)\b[^>]*>", para, block)


def main():
    src = open(sys.argv[1], encoding="utf-8").read()
    lines = src.splitlines()
    cmds, i = [], 0
    while i < len(lines):
        s = lines[i].strip()
        m = re.match(r'<(p|h[1-6]|table|ul|ol) id="([^"]+)"', s)
        if m:
            tag, eid = m.groups()
            if tag in ("table", "ul", "ol"):
                # Replace whole lists and tables: replacing a single <li>
                # makes OneNote drop its spacing.
                j, depth = i, 0
                while True:
                    depth += len(re.findall(rf"<{tag}\b", lines[j])) - lines[j].count(f"</{tag}>")
                    if depth <= 0:
                        break
                    j += 1
                block = "\n".join(x.strip() for x in lines[i:j + 1])
                i = j
            else:
                block = s
            new = fix_spacing(fix_runs(block), tag)
            if new != block:
                new = re.sub(r' id="[^"]+"', "", new)
                cmds.append({"target": eid, "action": "replace", "content": new})
        i += 1
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(cmds, f, ensure_ascii=False)
    print(f"{len(cmds)} replace commands, {sum(len(c['content']) for c in cmds)} chars")


if __name__ == "__main__":
    main()
