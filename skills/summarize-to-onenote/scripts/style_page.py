#!/usr/bin/env python3
"""Turn plain summary HTML into OneNote-ready HTML with inline fonts and spacing.

Usage: style_page.py <plain.html> <out.html>

Input may use: title, h1-h4, p, ul, ol, li, table, tr, th, td, b, strong,
i, em, a href, code, pre, br. Style attributes in the input are ignored.
"""
import html
import os
import sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import (BODY_SIZE, HEADING, LATIN, MONO, MONO_SIZE, PARA_MARGIN,  # noqa: E402
                   split_cjk)

BLOCKS = {"p", "li", "td", "th", "h1", "h2", "h3", "h4", "pre"}


class Styler(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.title = ""
        self.in_title = False
        self.block = None      # current block tag
        self.bold = 0
        self.italic = 0
        self.code = 0
        self.href = None

    def emit(self, s):
        self.out.append(s)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag in ("html", "head", "body", "meta"):
            return
        elif tag in ("ul", "ol"):
            self.emit(f"<{tag}>")
        elif tag == "table":
            self.emit('<table style="border:1px solid;border-collapse:collapse">')
        elif tag == "tr":
            self.emit("<tr>")
        elif tag in BLOCKS:
            self.block = tag
            if tag in HEADING:
                self.emit(f'<{tag} style="{HEADING[tag]}">')
            elif tag in ("td", "th"):
                self.emit(f'<td style="border:1px solid;{PARA_MARGIN}">')
                if tag == "th":
                    self.bold += 1
            elif tag == "pre":
                self.code += 1
                self.emit(f'<pre style="font-family:{MONO};font-size:{MONO_SIZE};{PARA_MARGIN}">')
            else:
                self.emit(f'<{tag} style="{PARA_MARGIN}">')
        elif tag in ("b", "strong"):
            self.bold += 1
        elif tag in ("i", "em"):
            self.italic += 1
        elif tag == "code":
            self.code += 1
        elif tag == "a":
            self.href = a.get("href")
        elif tag == "br":
            self.emit("<br />")

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag in ("ul", "ol", "tr", "table"):
            self.emit(f"</{tag}>\n")
        elif tag in BLOCKS:
            if tag in ("td", "th"):
                self.emit("</td>\n")
                if tag == "th":
                    self.bold -= 1
            else:
                if tag == "pre":
                    self.code -= 1
                self.emit(f"</{tag}>\n")
            self.block = None
        elif tag in ("b", "strong"):
            self.bold -= 1
        elif tag in ("i", "em"):
            self.italic -= 1
        elif tag == "code":
            self.code -= 1
        elif tag == "a":
            self.href = None

    def run(self, font, text, mono=False):
        style = f"font-family:{font}"
        if mono:
            style += f";font-size:{MONO_SIZE}"
        if self.bold:
            style += ";font-weight:bold"
        if self.italic:
            style += ";font-style:italic"
        text = html.escape(text, quote=False)
        if self.href:
            href = html.escape(self.href)
            return f'<a href="{href}" style="{style}">{text}</a>'
        return f'<span style="{style}">{text}</span>'

    def handle_data(self, data):
        if self.in_title:
            self.title += data
            return
        if self.block is None:
            return  # whitespace between block tags
        if self.block == "pre":
            self.emit(html.escape(data, quote=False))
            return
        if self.code:
            self.emit(self.run(MONO, data, mono=True))
            return
        data = " ".join(data.split("\n"))
        for font, piece in split_cjk(data):
            self.emit(self.run(font, piece))


def main():
    src, dst = sys.argv[1], sys.argv[2]
    p = Styler()
    p.feed(open(src, encoding="utf-8").read())
    p.close()
    body = "".join(p.out)
    page = (
        "<!DOCTYPE html><html><head>"
        f"<title>{html.escape(p.title.strip(), quote=False)}</title></head>"
        f'<body style="font-family:{LATIN};font-size:{BODY_SIZE}">\n{body}\n</body></html>'
    )
    with open(dst, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"wrote {dst}: title={p.title.strip()!r}, {len(page)} chars")


if __name__ == "__main__":
    main()
