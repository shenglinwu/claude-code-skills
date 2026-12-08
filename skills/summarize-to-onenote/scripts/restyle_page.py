#!/usr/bin/env python3
"""Build OneNote replace commands that bring an existing page up to the rules.

Usage: restyle_page.py <page-with-ids.html> <cmds.json> [<sent.html>]

The input is the page content downloaded with ?includeIDs=true. The output is
a JSON list of {"target", "action": "replace", "content"} commands for
update-onenote-page-content. Only elements that change are included. Text
and the user's own edits stay; only fonts, spacing and table lines change.

<sent.html> is the styled file that was first sent to OneNote. When given,
runs whose text was code there get the code font back.

OneNote behaviour this works around (tested on live pages):
- Replacing one <li>, or the <p> inside one, loses its spacing and fonts or
  splits the list, so lists and tables are replaced whole.
- A list whose id number is lower than the element just before it owns that
  element: replacing the list deletes it. That element is replaced together
  with the list, in the same command.
- An item that holds a sub-list always loses its own style; its spacing sits
  on the inner <p>. Such items are left as they are.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import BR, HEADING_MARGIN, MONO, MONO_SIZE, TABLE_OPEN, split_cjk  # noqa: E402

RUN = re.compile(r'<(span|a)((?: (?!style=)[a-z-]+="[^"]*")*) style="([^"]*)">([^<]*)</\1>')
ID = re.compile(r"\{([0-9a-f-]+)\}\{(\d+)\}")


def norm(text):
    return " ".join(html.unescape(text).split())


def sent_code(path):
    """Texts that were code runs in the file sent to OneNote."""
    s = open(path, encoding="utf-8").read()
    return {norm(t) for st, t in re.findall(r'<span style="([^"]*)">([^<]*)</span>', s)
            if "Maple Mono" in st and norm(t)}


def set_font(style, font):
    if "font-family:" in style:
        return re.sub(r"font-family:[^;\"]*", "font-family:" + font, style)
    return "font-family:" + font + (";" + style if style else "")


def fix_runs(block, code=frozenset()):
    def sub(m):
        tag, attrs, style, text = m.groups()
        if "Maple Mono" in style:
            return m.group(0)
        if norm(text) and norm(text) in code:
            style = set_font(style, MONO)
            if "font-size:" not in style:
                style += f";font-size:{MONO_SIZE}"
            return f'<{tag}{attrs} style="{style}">{text}</{tag}>'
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

    # Skip an <li> that starts with a <p>: OneNote keeps its spacing on the <p>.
    return re.sub(r"<(?:p|td)\b[^>]*>|<li\b[^>]*>(?!\s*<p\b)", para, block)


def fix_table(block):
    """Show table lines: OneNote keeps them only for the border attribute."""
    if re.match(r'<table\b[^>]*style="[^"]*border:\s*1px', block):
        return block
    block = re.sub(r"<table\b[^>]*>", TABLE_OPEN, block, count=1)
    return re.sub(r"border:\s*0px;?", "", block)


def fix(el, code):
    new = fix_spacing(fix_runs(el["block"], code), el["tag"])
    if el["tag"] == "table":
        new = fix_table(new)
    return re.sub(r"<br />(?!\n)", BR, new)


def read_elements(lines):
    """Top-level blocks in page order: tag, id, html."""
    els, i = [], 0
    while i < len(lines):
        s = lines[i].strip()
        m = re.match(r'<(p|h[1-6]|table|ul|ol) id="([^"]+)"', s)
        if m:
            tag, eid = m.groups()
            j = i
            if tag in ("table", "ul", "ol"):
                depth = 0
                while True:
                    depth += len(re.findall(rf"<{tag}\b", lines[j])) - lines[j].count(f"</{tag}>")
                    if depth <= 0:
                        break
                    j += 1
            block = "\n".join(x.strip() for x in lines[i:j + 1])
            els.append({"tag": tag, "id": eid, "block": block})
            i = j
        i += 1
    return els


def owns_previous(prev, el):
    """True when replacing el would also delete prev (see module notes)."""
    if el["tag"] not in ("ul", "ol", "table") or prev is None:
        return False
    a, b = ID.search(prev["id"]), ID.search(el["id"])
    return bool(a and b and a.group(1) == b.group(1) and int(a.group(2)) > int(b.group(2)))


def main():
    src = open(sys.argv[1], encoding="utf-8").read()
    code = sent_code(sys.argv[3]) if len(sys.argv) > 3 else frozenset()
    els = read_elements(src.splitlines())
    for el in els:
        el["new"] = fix(el, code)

    cmds, skip = [], set()
    for k in range(len(els) - 1, -1, -1):  # back to front, to see owners first
        el = els[k]
        if k in skip:
            continue
        prev = els[k - 1] if k else None
        if owns_previous(prev, el):
            # Send both in one command whenever either changes.
            if el["new"] != el["block"] or prev["new"] != prev["block"]:
                content = prev["new"] + "\n" + el["new"]
                cmds.append({"target": el["id"], "action": "replace", "content": content})
            skip.add(k - 1)
        elif el["new"] != el["block"]:
            cmds.append({"target": el["id"], "action": "replace", "content": el["new"]})
    cmds.reverse()
    for c in cmds:
        c["content"] = re.sub(r' id="[^"]+"', "", c["content"])
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(cmds, f, ensure_ascii=False)
    print(f"{len(cmds)} replace commands, {sum(len(c['content']) for c in cmds)} chars")


if __name__ == "__main__":
    main()
