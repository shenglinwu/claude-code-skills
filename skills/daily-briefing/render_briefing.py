#!/usr/bin/env python3
"""Render a daily briefing from structured data into one HTML page (inline CSS, fonts from Google Fonts).

Usage: python3 render_briefing.py items.json briefing-YYYY-MM-DD.html

items.json:
{
  "lang": "zh-Hant-TW",
  "title": "科技新聞精選 2026-12-02",
  "window": "2026/12/01 08:58 至 2026/12/02 08:58（台北時間）",
  "count": 40,
  "categories": [
    {"name": "焦點新聞", "items": [
      {"source": "The New Stack", "time": "12/02 01:45",
       "title": "...", "original_title": "...",
       "summary": ["paragraph", "..."],
       "note": "optional: what a thin summary was based on",
       "advice": ["paragraph"],
       "links": [{"label": "The New Stack", "url": "https://..."}]}
    ]}
  ]
}

All strings are plain text; this script escapes them. Empty categories are dropped.
The design (Hallmark layout, slate accent on cool neutrals) lives in CSS below; change it here, not per run.
"""
import html
import json
import re
import sys

CSS = """/* Hallmark · shape: Index-First · genre: editorial · theme: Loom (deal 3/3, seed daily-tech-news-digest-09bf·62e8f143·2026-12-02·r0) · redesign: full · copy: verbatim
 * hero: Ledge, the masthead sits low on the ink rule over the day's contents · nav: edge-aligned, a home link to the contents then the category row, sticky, ink rule under · footer: none, the last story ends the page · imagery: none · signature: the day's headlines as a ruled contents page on the first screen · paper: cool neutral, dark mode cool charcoal
 * axes: light/sans/cool · posture: committed · contrast: pass · fold: pass · v2.0.0 */
/* Hallmark · pre-emit critique: P4 H5 E4 S4 R5 V4 · weakest: S, a contents page fits any digest; made it this one by numbering every story once and running the number through index, margin and anchor */
/* Hallmark · waive 44c · Index-First, the contents section starts at 321px on the same first screen · forty headlines are why a reader opens the briefing, so the masthead stays short and the contents fill the fold */
/* Restyled for avoid-ui-smells: no ecru paper, no display serif, no indigo; slate #324856 accent, sans display */
/* Hallmark · answered F1 · the one straight quote sits inside a pip install command, where straight quotes are correct */
/* Hallmark · answered F2 · copy is verbatim news text; the three-period ellipsis is the source's own */
:root {
  color-scheme: light dark;
  --space-3xs: 2px; --space-2xs: 4px; --space-xs: 8px; --space-sm: 12px; --space-md: 16px; --space-lg: 24px; --space-xl: 40px; --space-2xl: 64px; --space-3xl: 96px; --space-4xl: 144px;
  --text-xs: 0.8125rem; --text-sm: 0.875rem; --text-md: 1rem; --text-body: 1.0625rem; --text-lg: 1.25rem; --text-xl: 1.5625rem;
  --text-display: clamp(2.5rem, 3.6vw + 1rem, 4.5rem); --text-section: clamp(2rem, 2.5vw + 1rem, 3.25rem);
  --text-title: clamp(1.25rem, 0.6vw + 0.95rem, 1.5rem); --text-num: clamp(2.25rem, 1.6vw + 1.4rem, 3rem); --text-lead: clamp(1rem, 0.3vw + 0.9rem, 1.1875rem);
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1); --dur-micro: 120ms; --dur-short: 220ms;
  --container: 1200px; --gutter: 64px; --gap-columns: 40px; --section-gap-s: 64px; --section-gap: 96px; --section-gap-l: 128px; --measure: 40em;
  --z-sticky-nav: 300;
  --color-paper: oklch(98.5% 0.003 235); --color-paper-2: oklch(95.5% 0.006 235); --color-paper-3: oklch(90% 0.01 235);
  --color-ink: oklch(21% 0.015 235); --color-ink-2: oklch(31% 0.015 235); --color-muted: oklch(47% 0.015 235);
  --color-rule: oklch(87% 0.008 235); --color-rule-ink: oklch(21% 0.015 235);
  --color-accent: oklch(39.5% 0.04 235); --color-accent-2: oklch(31% 0.035 235); --color-accent-ink: oklch(98.5% 0.003 235); --color-focus: oklch(47% 0.08 235);
  --font-display: var(--font-body);
  --font-body: "Hanken Grotesk", "Iansui", "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", ui-sans-serif, system-ui, sans-serif;
  --rule-hair: 1px; --rule-ink: 2px; --display-weight: 500; --tracking-display: -0.02em;
}
@media (prefers-color-scheme: dark) {
  :root {
    --color-paper: oklch(22% 0.012 235); --color-paper-2: oklch(26.5% 0.014 235); --color-paper-3: oklch(31% 0.016 235);
    --color-ink: oklch(91% 0.006 235); --color-ink-2: oklch(84% 0.008 235); --color-muted: oklch(72% 0.012 235);
    --color-rule: oklch(35% 0.014 235); --color-rule-ink: oklch(68% 0.012 235);
    --color-accent: oklch(79% 0.05 225); --color-accent-2: oklch(86% 0.04 225); --color-accent-ink: oklch(22% 0.012 235); --color-focus: oklch(79% 0.08 225);
  }
}
*, *::before, *::after { box-sizing: border-box; }
html, body { overflow-x: clip; }
html { scroll-padding-top: var(--space-3xl); scrollbar-color: var(--color-muted) var(--color-paper); }
body { margin: 0; background: var(--color-paper); color: var(--color-ink); font-family: var(--font-body); font-size: var(--text-body); line-height: 1.8; -webkit-font-smoothing: antialiased; }
::selection { background: color-mix(in oklab, var(--color-accent) 22%, transparent); color: var(--color-ink); }
:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
h1, h2, h3 { margin: 0; overflow-wrap: break-word; min-width: 0; text-wrap: balance; font-synthesis: none; }
h1, h2 { font-family: var(--font-display); font-weight: var(--display-weight); letter-spacing: var(--tracking-display); line-height: 1.15; }
p { margin: 0; text-wrap: pretty; }
a { color: inherit; text-decoration-thickness: 1px; text-underline-offset: 0.2em; text-decoration-color: var(--color-rule); transition: text-decoration-color var(--dur-short) var(--ease-out), color var(--dur-short) var(--ease-out); }
a:hover { text-decoration-color: var(--color-accent); color: var(--color-accent); }
a:active { color: var(--color-accent-2); }
.container { width: 100%; max-width: var(--container); margin-inline: auto; padding-inline: var(--gutter); }
.num { font-variant-numeric: tabular-nums; }

.topnav { position: sticky; top: 0; z-index: var(--z-sticky-nav); background: var(--color-paper); border-bottom: var(--rule-ink) solid var(--color-rule-ink); }
.topnav ul { list-style: none; margin: 0 auto; display: flex; gap: var(--space-lg); overflow-x: auto; white-space: nowrap; scrollbar-width: none; }
.topnav a { display: inline-flex; align-items: baseline; gap: var(--space-xs); padding-block: var(--space-sm); font-size: var(--text-sm); font-weight: 500; text-decoration: none; border-bottom: var(--rule-ink) solid transparent; margin-bottom: calc(-1 * var(--rule-ink)); }
.topnav a:hover { border-bottom-color: var(--color-accent); }
.topnav b { font-weight: 400; color: var(--color-muted); }
.topnav .home { align-items: center; padding-inline-end: var(--space-lg); border-inline-end: var(--rule-hair) solid var(--color-rule); }
.topnav .home svg { width: 16px; height: 16px; flex: none; }

.mast { padding-block: var(--section-gap-s) var(--space-lg); }
.mast-head { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: var(--gap-columns); align-items: end; padding-bottom: var(--space-lg); border-bottom: var(--rule-ink) solid var(--color-rule-ink); }
.mast h1 { font-size: var(--text-display); max-width: none; }
.mast h1 span { display: block; }
.mast-facts { display: grid; gap: var(--space-2xs); justify-items: end; text-align: end; font-size: var(--text-lead); color: var(--color-muted); line-height: 1.5; }
.mast-facts .win { white-space: nowrap; }
.mast-facts .count { color: var(--color-ink); font-weight: 500; }
.contents { padding-bottom: var(--section-gap-l); }
.index { columns: 3; column-gap: var(--gap-columns); column-rule: var(--rule-hair) solid var(--color-rule); }
.index-group { break-inside: avoid; margin-bottom: var(--space-xl); }
.index-cat { display: flex; justify-content: space-between; align-items: baseline; padding-bottom: var(--space-xs); margin-bottom: var(--space-xs); border-bottom: var(--rule-hair) solid var(--color-rule); font-size: var(--text-sm); font-weight: 500; color: var(--color-muted); }
.index-cat a { text-decoration: none; color: var(--color-ink); }
.index ol { list-style: none; margin: 0; padding: 0; }
.index li a { display: grid; grid-template-columns: 2em minmax(0, 1fr); gap: var(--space-xs); padding-block: var(--space-2xs); font-size: var(--text-md); line-height: 1.6; text-decoration: none; }
.index .t { font-size: var(--text-md); }
.index li a:hover .t { text-decoration: underline; text-decoration-color: var(--color-accent); }
.index .n { color: var(--color-muted); text-align: end; }

.cat { margin-bottom: var(--section-gap); scroll-margin-top: var(--space-2xl); }
.cat-head { display: flex; justify-content: space-between; align-items: baseline; gap: var(--space-md); padding-bottom: var(--space-md); border-bottom: var(--rule-ink) solid var(--color-rule-ink); }
.cat-head h2 { font-size: var(--text-section); }
.cat-head .cat-n { font-size: var(--text-sm); color: var(--color-muted); }

.item { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 9fr); gap: var(--gap-columns); padding-block: var(--space-xl); border-bottom: var(--rule-hair) solid var(--color-rule); scroll-margin-top: var(--space-2xl); }
.item-meta { display: grid; align-content: start; gap: var(--space-2xs); font-size: var(--text-sm); color: var(--color-muted); line-height: 1.5; }
.item-meta .big { font-family: var(--font-display); font-weight: var(--display-weight); letter-spacing: var(--tracking-display); font-size: var(--text-num); line-height: 1; color: var(--color-ink); margin-bottom: var(--space-xs); }
.item-meta .src { color: var(--color-ink); font-weight: 500; }
.item-body { max-width: var(--measure); display: grid; gap: var(--space-md); overflow-wrap: anywhere; }
.item h3 { font-size: var(--text-title); font-weight: 500; line-height: 1.45; }
.item .orig { font-size: var(--text-sm); color: var(--color-muted); line-height: 1.5; margin-top: calc(-1 * var(--space-xs)); }
.item .note { font-size: var(--text-sm); color: var(--color-muted); }
.adv { background: var(--color-paper-2); padding: var(--space-md) var(--space-lg); display: grid; gap: var(--space-xs); }
.adv-h { font-size: var(--text-sm); font-weight: 500; color: var(--color-accent); }
.links { display: flex; flex-wrap: wrap; gap: var(--space-xs) var(--space-lg); font-size: var(--text-sm); }
.links a { font-weight: 500; text-decoration-color: var(--color-muted); }

@media (max-width: 60rem) {
  :root { --gutter: 24px; --section-gap-s: 48px; --section-gap: 72px; --section-gap-l: 96px; --gap-columns: 24px; }
  .mast-head { grid-template-columns: minmax(0, 1fr); }
  .mast-facts { justify-items: start; text-align: start; }
  .mast-facts .win { white-space: normal; }
  .index { columns: 2; }
  .item { grid-template-columns: minmax(0, 1fr); gap: var(--space-md); }
  .item-meta { grid-template-columns: auto minmax(0, 1fr); grid-template-rows: auto auto; column-gap: var(--space-md); align-items: end; }
  .item-meta .big { grid-row: span 2; margin-bottom: 0; }
}
@media (max-width: 40rem) {
  :root { --gutter: 16px; --section-gap-s: 40px; --section-gap: 56px; --section-gap-l: 72px; }
  .index { columns: 1; }
  .adv { padding: var(--space-md); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition-duration: 0.01ms !important; scroll-behavior: auto !important; }
}
"""


# Web fonts: Latin in Hanken Grotesk, Chinese in Iansui (芫荽).
# Google serves Iansui in unicode-range slices, so a page loads only the characters it uses.
# Offline, the page falls back to the system fonts in the stacks above.
FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500'
    '&amp;family=Iansui&amp;display=swap">'
)

# Back to the masthead and the contents list; the house is drawn in the text colour.
HOME = (
    '<li><a class="home" href="#top"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" '
    'stroke-linejoin="round" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5"/><path d="M3.5 6.5V13.5h9V6.5"/>'
    '<path d="M6.5 13.5v-4h3v4"/></svg>目錄</a></li>'
)

# A folded newspaper: masthead bar, a picture block and column lines, in the page's slate on white.
FAVICON = "data:image/svg+xml," + (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
    "<path d='M4 6h20v20H7a3 3 0 0 1-3-3z' fill='%23f7f9fa' stroke='%23324856' stroke-width='2' stroke-linejoin='round'/>"
    "<path d='M24 11h4v12a3 3 0 0 1-3 3h-1' fill='%23f7f9fa' stroke='%23324856' stroke-width='2' stroke-linejoin='round'/>"
    "<rect x='7.5' y='9' width='13' height='3.5' fill='%23324856'/>"
    "<rect x='7.5' y='15' width='6' height='6' fill='%23324856' opacity='.4'/>"
    "<path d='M15.5 15.5h5M15.5 18.5h5M15.5 21.5h5' stroke='%23324856' stroke-width='1.5'/>"
    "</svg>"
)


def e(text):
    return html.escape(str(text), quote=True)


# Chinese text takes full-width punctuation. The fields below are written in the output
# language; original_title, source and links are left exactly as published.
ZH_FIELDS = ("title", "note")
ZH_LIST_FIELDS = ("summary", "advice")
CJK = "\u3000-\u303f\u3400-\u9fff\uf900-\ufaff\uff00-\uffef"
FULL = {",": "，", ":": "：", ";": "；", "?": "？", "!": "！"}
_MARK = re.compile(rf"(?<=[{CJK}%])[,:;?!]|[,:;?!](?=[{CJK}])")
_PAREN = re.compile(rf"\(([^()]+)\)")
_CJK_CHAR = re.compile(rf"[{CJK}]")
# What may stay ASCII: numbers and times (1,000 / 08:58), URLs, empty calls like lead().
_ALLOWED = re.compile(r"\d[,:]\d|://|\(\)")


def fix_punct(text):
    """Turn ASCII , : ; ? ! ( ) into full-width where they clearly sit in Chinese text.

    A mark is changed when it touches a Chinese character or follows a percent sign. A pair of parentheses is changed
    when it holds Chinese or touches Chinese on either side, so code such as lead() and
    REPACK (CONCURRENTLY) keeps its ASCII form.
    """
    text = _MARK.sub(lambda m: FULL[m.group()], text)

    def paren(m):
        before = text[m.start() - 1] if m.start() else ""
        after = text[m.end()] if m.end() < len(text) else ""
        if _CJK_CHAR.search(m.group(1)) or _CJK_CHAR.match(before) or _CJK_CHAR.match(after):
            return f"（{m.group(1)}）"
        return m.group()

    for _ in range(3):  # nested or adjacent pairs settle in a pass or two
        new = _PAREN.sub(paren, text)
        if new == text:
            break
        text = new
    return _MARK.sub(lambda m: FULL[m.group()], text)


def leftover_punct(text):
    """ASCII marks still in Chinese text after fix_punct, with some context, for a person to judge."""
    out = []
    for m in re.finditer(r"[,:;?!()]", text):
        a, b = max(0, m.start() - 2), m.end() + 2
        if _ALLOWED.search(text[a:b]):
            continue
        out.append(text[max(0, m.start() - 12) : m.end() + 12])
    return out


def normalize(data):
    """Fix punctuation in the Chinese fields; return a list of (item number, field, context) to review."""
    if not str(data.get("lang", "zh")).startswith("zh"):
        return []
    review, n = [], 0
    for cat in data["categories"]:
        for it in cat.get("items", []):
            n += 1
            for f in ZH_FIELDS:
                if it.get(f):
                    it[f] = fix_punct(it[f])
                    review += [(n, f, c) for c in leftover_punct(it[f])]
            for f in ZH_LIST_FIELDS:
                it[f] = [fix_punct(p) for p in it.get(f, [])]
                review += [(n, f, c) for p in it[f] for c in leftover_punct(p)]
    return review


def render(data):
    cats = [c for c in data["categories"] if c.get("items")]
    total = sum(len(c["items"]) for c in cats)
    count = data.get("count", total)
    title = data["title"]
    window = data["window"]

    nav, index, sections = [], [], []
    n = 0
    for ci, cat in enumerate(cats):
        cid = f"c{ci}"
        k = len(cat["items"])
        nav.append(f'<li><a href="#{cid}">{e(cat["name"])} <b class="num">{k}</b></a></li>')
        rows, items = [], []
        for it in cat["items"]:
            n += 1
            rows.append(f'<li><a href="#n{n}"><span class="n num">{n}</span><span class="t">{e(it["title"])}</span></a></li>')
            summary = "".join(f"<p>{e(p)}</p>" for p in it.get("summary", []))
            note = f'<p class="note">{e(it["note"])}</p>' if it.get("note") else ""
            advice = ""
            if it.get("advice"):
                advice = '<div class="adv"><p class="adv-h">建議</p>' + "".join(f"<p>{e(p)}</p>" for p in it["advice"]) + "</div>"
            links = " ".join(
                f'<a href="{e(l["url"])}" target="_blank" rel="noopener">{e(l["label"])}</a>' for l in it.get("links", [])
            )
            orig = f'<p class="orig">{e(it["original_title"])}</p>' if it.get("original_title") else ""
            items.append(
                f'<article class="item" id="n{n}">'
                f'<div class="item-meta"><span class="big num">{n}</span><span class="src">{e(it["source"])}</span>'
                f'<span class="num">{e(it["time"])}</span></div>'
                f'<div class="item-body"><h3>{e(it["title"])}</h3>{orig}{summary}{note}{advice}'
                f'<div class="links">{links}</div></div></article>'
            )
        index.append(
            f'<div class="index-group"><p class="index-cat"><a href="#{cid}">{e(cat["name"])}</a><span class="num">{k}</span></p>'
            f'<ol>{"".join(rows)}</ol></div>'
        )
        sections.append(
            f'<section class="cat" id="{cid}"><div class="cat-head"><h2>{e(cat["name"])}</h2><span class="cat-n num">{k}</span></div>'
            + "\n".join(items) + "</section>"
        )

    head, _, tail = title.rpartition(" ")
    h1 = f"<span>{e(head)}</span> <span class=\"num\">{e(tail)}</span>" if head else e(title)
    desc = f"{title}：涵蓋時間 {window}，共 {count} 則"
    return (
        f'<!doctype html><html lang="{e(data.get("lang", "zh-Hant-TW"))}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><link rel="icon" href="{FAVICON}">'
        f'<meta name="description" content="{e(desc)}">{FONTS}<style>\n{CSS}</style></head>\n<body>\n'
        f'<nav class="topnav" aria-label="分類"><ul class="container">{HOME}{"".join(nav)}</ul></nav>\n'
        f'<header class="mast container" id="top"><div class="mast-head"><h1>{h1}</h1>'
        f'<div class="mast-facts"><p class="win">涵蓋時間：{e(window)}</p><p class="count">共 {count} 則</p></div></div></header>\n'
        f'<section class="contents container" aria-label="目錄"><div class="index">{"".join(index)}</div></section>\n'
        f'<main class="container">\n' + "\n".join(sections) + "\n</main></body></html>\n"
    )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: render_briefing.py items.json out.html")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    for n, field, context in normalize(data):
        print(f"check punctuation: item {n} {field}: …{context}…", file=sys.stderr)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(render(data))
