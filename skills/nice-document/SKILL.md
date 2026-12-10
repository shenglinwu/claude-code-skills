---
name: "nice-document"
model: sonnet
description: "Create high-quality A4 documents (white papers, business reports, research briefs, executive summaries) as one HTML file that reads as a single scrolling web page on screen, with a linked table of contents; it also prints to A4 pages, so a PDF is available on request (not made by default): a split hero with a base-colour field, big bold DM Sans section numbers, soft tinted tiles, light framed tables, stat tiles, charts, pull quotes, process flows and code or terminal blocks with Copy buttons in nice-palette colours, DM Sans throughout (DM Mono for code only); print keeps dark section bands. Use when the user asks for a white paper, report, brief or other polished multi-page document. Optional argument: base colour hex or preset."
---

# Nice Document

Generates single-file HTML documents with two views of the same markup:

| View | When | Layout |
|---|---|---|
| **Web (default)** | Opening the HTML file | A designed web page at 85% zoom on tinted paper, in a capped 12-column container. A **top bar** with the title and a **Chapters** button (a drawer from the right; a fixed contents rail on screens 1600 px and wider). A **split hero**: title, abstract and two buttons on the left, the base-colour field on the right holding the **hero figure** (up to three soft tiles with the document's key facts). Optional **part bands** (full-width base-colour bands) group the sections. Each section opens with a big DM Sans number (weight 800, lining tabular figures) in accent ink hanging in the left margin, the title at section size and a thin 1 px rule above; the body sits on columns 3 to 12. The closing section sits on grey paper, then a **colophon** footer. Inner blocks are soft tinted tiles; tables have a thin rounded frame. Web extras: reading progress bar, hover on tiles and table rows, smooth scrolling, code blocks with a Copy button. One column on phones |
| **A4 pages** | Print, PDF, or `?view=pages` in the URL | Fixed **A4 pages (210 × 297 mm)**, one page per sheet, dark header band on every page, numbered footers, the cover card across a split. Code blocks stay dark, long code lines wrap, and the web extras (top bar, hero figure and buttons, part bands, colophon) are hidden |

You author A4 pages; the web view comes from the CSS and the script, so plan and verify every page against A4. The web view is the main format and the one the user opens; the A4 pages are its printable form.

**The deliverable is the HTML file only.** Make a PDF file for the user only when they ask for one. The test PDF in Verify is a throwaway check: write it to a temporary folder, never next to the user's files, and do not hand it over. On screen the look is an editorial web page (see the Web row above). In print it is a corporate white-paper style: a full-width dark header band on every page with the section name and number, light rounded panels, big-number stat tiles, simple bar and line charts, dark-header tables, dark pull-quote panels with bold DM Sans text, arrow process flows and one-line takeaway banners. Colours come from the **nice-palette** skill, and the DM Sans type, icon circles and side-colour cycle make it a sibling of **nice-presentation**. Colour never appears as a stripe or edge: no multi-colour strips, no thick or coloured top or left borders on any block, no short bars above titles. On screen every inner block (card, stat, panel, note, banner) is a plain soft tinted tile with 8 px corners and no border.

There is **no style-discovery phase**. The look is fixed; your job is content, structure and choosing the right page pattern for each page. The only variations are the base colour (palette argument) and how side colours are spread across items.

## Files in this skill

- `nice-document-sample.html`: a complete 9-page sample that uses every component (code and terminal blocks are on page 4). **It is the source of the Base CSS (print, A4 and the screen edition in section 16) and the script.** Read it before generating.
- `palette.py`: generates base-colour tokens for a different base colour (same script as nice-presentation).

## Non-negotiables

1. **One self-contained HTML file.** Inline CSS and JS. The only external resource is the Google Fonts link (DM Sans in weights 400 to 800 with italics, and DM Mono; copy it from the sample). Images go in an `assets/` folder next to the file, or are inlined as base64 if the user wants one file.
2. **Copy the whole `<style>` block and the closing `<script>` from `nice-document-sample.html` verbatim.** Edit only `:root` tokens, and put any document-specific rules in a `/* === DOCUMENT-SPECIFIC === */` block at the end of the `<style>`. A document-specific rule that sets a font size or padding in pt or mm (for A4) also needs a screen rule inside `@media screen { html:not(.paged) … }` in px: body text in tiles 16 to 17px, tile titles 18 to 20px, small labels and captions at least 14px. Without it the block keeps its small print size on screen and looks tiny inside a big tile.
3. **Every page is an `<article class="page">` inside `<main class="doc">`, grouped in `<section class="part">` wrappers (see Screen structure).** In print, pages have a fixed A4 height. Nothing flows from one page to the next: when content does not fit, you move blocks to a new page yourself. On screen the same sections join into one web page; a section continued on a second page gets `class="page cont"` so its repeated title is hidden in the web view (leave `cont` off when the band has its own sub-title).
4. **Every contents row is a working link.** Give each section's first page an id (`<article class="page" id="s03">`, from the band number) and wrap each `.toc` row in `<a href="#s03">`. The link scrolls in the web view and becomes a clickable PDF link (Chrome and Edge keep internal links when printing). The script also builds the web view's contents sidebar from these same rows (number + title), so the sidebar needs no markup of its own; the sidebar heading is the page `<title>`, and the top bar's **Chapters** button opens it. The script rewrites each `.toc-p` page number from the A4 page that holds the target, so the numbers are always right; still write the expected number as a fallback.
5. **Author sizes in mm and pt**, never px or vw. Never set fixed heights on panels, cards, stats or table cells; let them grow to fit their text. Charts and figures are the only blocks with a set height (`--lc-h`, `--h`, `--fig-h`).
6. **No overflow, no clipped text.** Text must never run outside its card or panel, and tables must never be cut off at the bottom. The self-check script outlines any block that spills (see Verify).
7. Never put workflow text in the document ("template", "layout", "placeholder", file names). Never invent statistics: use the user's numbers, or label sample figures as illustrative.

## Workflow

### Phase 1: Content discovery
Ask together, in one structured question round, only what the user has not already said:
1. **Document type**: White paper / Business report / Research brief / Executive summary / Other.
2. **Length**: Short (3 to 5 pages) / Medium (6 to 10) / Long (11+).
3. **Content**: Full draft ready / Notes and data / Topic only (you research and write).
4. **Branding**: organisation name, document title, date or edition, website, base colour (default galaxy, slate `#324856`).

If the user gave content and is clearly in a hurry, assume Medium and say so.

### Phase 2: Outline
Plan page by page: band title, band number and the blocks on each page. Default arc:

Cover → Contents → Executive summary → [section pages]×N → Conclusion and references.

Rules: one section per page in short papers; a long section may take two pages with the same band title and number. Every content page has 3 to 6 blocks and opens with the main point (a panel with a `.key` line, a `.lead` paragraph or a stat row), then shows the evidence. Use a dark `.quote` or `.banner` at most once per page. For documents over 8 pages, show the outline (one line per page) and get a quick OK before generating.

### Phase 3: Generate
Assemble: head (title, a one-sentence `<meta name="description">`, the sample's fonts link) → copied `<style>` → `<body>` → `header.topbar` → `<main class="doc">` → the part wrappers holding the pages → `</main>` → `footer.site-foot` → copied `<script>` → `</body></html>`. If a palette argument was given, run `python3 palette.py <hex or preset>` from this skill folder and paste its token lines over the same-named lines in `:root`. Its `--dark`, `--dark-rgb` and `--on-dark` lines replace the same lines in `:root`. Use its `--letterbox` value for `--desk` (the screen colour behind the pages) and ignore `--shell`.

Copy the structure of the patterns you need from the sample, **never its wording or numbers**.

### Phase 4: Verify (do not skip)
Open the file in headless Chromium and check three things: the self-check result, pictures of the pages it needs (see Pass criteria), and a test print. `outdir` must be a temporary folder (scratchpad), not the user's folder.

```python
import asyncio, sys
from playwright.async_api import async_playwright
async def main(path, outdir):
    async with async_playwright() as p:
        try: b = await p.chromium.launch()
        except Exception: b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 900, 'height': 1200}, device_scale_factor=1); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + path); await pg.wait_for_timeout(1500)
        await pg.screenshot(path=f'{outdir}/web.png', full_page=True)   # default web view: one page
        await pg.goto('file://' + path + '?view=pages'); await pg.wait_for_timeout(1500)
        ds = lambda k: pg.evaluate(f"document.documentElement.dataset.{k}")
        print('overflow blocks:', await ds('overflow'))
        print('under-filled pages:', await ds('underfilled') or 'none')
        print('broken contents links:', await ds('badlinks'))
        pages = await pg.query_selector_all('.page')
        for i, el in enumerate(pages): await el.screenshot(path=f'{outdir}/page-{i+1:02d}.png')
        await pg.emulate_media(media='print')
        await pg.pdf(path=f'{outdir}/test-print.pdf', prefer_css_page_size=True, print_background=True)   # throwaway check, not a deliverable
        pdf = open(f'{outdir}/test-print.pdf', 'rb').read()
        print('html pages:', len(pages), 'pdf pages:', pdf.count(b'/MediaBox'))
        print('pdf contents links:', pdf.count(b'/Subtype /Link'), 'of', await pg.evaluate("document.querySelectorAll('.toc a').length"))
        print('JS errors:', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
```

Without Playwright, any Chrome or Edge can do the test print: `chrome --headless=new --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf=/tmp/test-print.pdf file:///path/doc.html`, and `--dump-dom` shows the `data-overflow`, `data-underfilled` and `data-badlinks` attributes on `<html>`. The self-check always measures the A4 layout, even in the web view. Every PDF page should have `/MediaBox [0 0 595 842]` (A4 in points, give or take a fraction).

Pass criteria:
- `overflow blocks: 0`. If not, the flagged block has a dashed red outline on screen: shorten it, move a block to another page, or split the page.
- `broken contents links: 0`, and `pdf contents links` equals the number of contents rows. A broken row gets a dashed red outline; fix its `href` or the target `id`.
- `pdf pages` equals `html pages`. One more PDF page than HTML pages means a page overflowed in print.
- No page under 70% full (`data-underfilled`). Fix by enlarging charts (`--lc-h`, `--h`, `--fig-h`), adding a block that carries real content, merging with the next page, or adding `.spread` to `.content` to share the spare room evenly.
- Look at `web.png` for the web view: the top bar; the hero with the title, abstract, two buttons and the hero figure on the base-colour field, all on the first screen; part bands; each section opening with its big number and title once; no sheet edges, dark page bands or page footers; soft tiles with no thick top or left lines; the colophon at the end. Click **Chapters**: the drawer lists every section and nothing in it is cut off. At 320 px wide nothing scrolls sideways.
- Text size in the web view: at 1440 px wide, no running text inside `.content` is under 14px (pills, code labels and SVG text excepted). Check with `[...document.querySelectorAll('.content *')].filter(e => e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) < 14)`; the list should hold only those exceptions.
- Code blocks: in `web.png` each one has its Copy button; in the page pictures long lines wrap inside the dark block and nothing is cut off.
- Look at the page pictures for the cover, one content page, and every page the self-check flagged, for cramped text, single orphan words in headings, tables with one-word columns, and empty-looking areas. Do not open the other page pictures: the self-check already measures overflow and fill on every page.

### Phase 5: Deliver
Save `<document-name>.html` (plus `assets/` if any) where the user asked, or next to their files. Do not save a PDF unless the user asked for one. Tell the user that opening the file shows one scrolling web page with a clickable contents list, and mention the base colour or palette name used. In one line, say a PDF is optional: **Ctrl+P → Save as PDF** with margins "None" and "Background graphics" on gives A4 pages with clickable contents links, or you can make it for them. If the user asked for a PDF, run the Verify script with `outdir` set to their folder and name the file `<document-name>.pdf`.

## Colour system

Colours come from **nice-palette**. If that skill is available and its values differ from the `:root` tokens in the sample (it was updated later), its colours win: copy its values over the matching tokens.

How the template's colours map to the palette:

| Template colour | Role | nice-palette token |
|---|---|---|
| Header band, table header, quote, banner and dark panels | Dark structure: a soft gray, never near-black | `--dark` `#4C565D` (accent text on it: `--on-dark` `#C5CBCF`) |
| Bright blue big numbers, bold key lines | Accent text | `--accent` `#283A45` |
| Blue and cyan chart bars and lines | Data fills | `--accent-mid` `#324856`, then the side-colour cycle |
| Light cyan highlighted tile or card | Highlighted item | solid `--accent` stat (`.stat.hl`), stronger tint card (`.card.hl`) |
| Light gray panels and cards | Panels | `--surface` `#F3F4F5` |
| Teal cover band | Cover | `--accent-mid` with `--bg` above it |
| Code and terminal blocks | Code background | `--code-bg`, a mix of `--dark` and `--ink` |

Rules:
- **Base colour carries the structure**: band numbers, accent text, key lines, single-series charts, highlights. Side colours only decorate repeated items: the tint and number colour of stat tiles, card tints and icon circles, flow step circles, second and later chart series. Never mark a tile or card with a coloured top edge or a short bar above its title; colour comes from the tint and the icon circle, as in nice-presentation. Never use side colours for headings or body text.
- **Four colours at most.** A document uses the base colour plus three side colours, held in three slots named orange, grape and mint, and nothing else. In the default galaxy palette the slots hold ochre `#D18237` (orange), plum `#8A5A8C` (grape) and green `#2E8B6E` (mint); in blue-green they hold dark orange, grape and mint. nice-palette also defines gold and amber brown; this skill does not use them. Cinnabar red is the one exception: it marks failed, negative or high-risk status only (`.pill.bad`) and never decorates items. Neutrals (white, `--ink`, `--dark`, the text grays and metallic gray for inactive items) do not count as colours. `--ink` is for text only; every dark background uses the gray `--dark`, because near-black blocks look too heavy. The one exception is code and terminal blocks: they use `--code-bg` (computed from `--dark` and `--ink`, so it follows the palette) because code reads best on an editor-dark background. Their syntax colours are light versions of the same slots: keywords orange, success output mint, errors cinnabar (problems only, as for pills). If the base colour is close to one of the three (for example a plum or mint base), use the other two side colours instead of bringing in a new one.
- **`.tone-cycle`** on a container colours its children in order: base → orange → grape → mint slots, then repeat (galaxy: slate → ochre → plum → green). Add it to rows of stats, cards and flows. Use an explicit `.tone-*` class when colour carries meaning.
- **Charts**: one series is the base colour only; never colour each bar differently just for decoration. A second series is orange (`.tone-orange`). Mark one bar as special with `.tone-ink` or a `.tone-*` that means something.
- **Status pills** have fixed meanings: `.pill.ok` mint (done, good), `.pill.warn` orange (in progress, medium), `.pill.bad` cinnabar red (failed, high risk; the one colour allowed outside the four), `.pill.info` base colour (planned, active), `.pill.off` gray (queued, inactive).

## Palette argument

One optional argument: a base colour as a hex code or preset name (`blue-green` #0D98BA, `steel-blue` #4682B4, `teal` #2A9D8F, `plum` #9A4A9A, `amber` #C27530), or a named palette with its own side colours (`galaxy` #324856, the default, and `natural` #6C838B). Run `python3 palette.py "#4682B4"` or `python3 palette.py galaxy` and paste its output over the matching `:root` lines. For a hex or a base-only preset, the side colours are the blue-green ones. If the base is close to a side colour, give clashing items an explicit `.tone-*`.

The script always prints the three side-colour lines too (`--c-orange`, `--c-grape`, `--c-mint`); paste them over the same lines in `:root`. Galaxy and natural (from nice-palette) put their own colours in these slots. Every other preset or hex gets the blue-green side colours: dark orange `#FF8C00`, grape `#6F2DA8`, mint `#00AB78`. The class names stay the same, so `.tone-orange` simply shows the palette's colour in that slot:

| Slot (class) | Meaning | Galaxy | Natural |
|---|---|---|---|
| base | structure, info | slate `#324856` | gray-blue `#6C838B` |
| orange | warning, in progress | ochre `#D18237` | amber `#C7901E` |
| grape | decoration only | plum `#8A5A8C` | mauve `#9E6D70` |
| mint | success, done | green `#2E8B6E` | green `#3D8B5A` |

Cinnabar red stays for failed status only.

## Page patterns (from the reference templates)

Each pattern below is used in the sample; find it by the comment above each `<section>`.

1. **Cover** (`.page.cover`, sample page 1): in print the page is split, light `--bg` on top and the base colour below, with a rounded card across the split holding the DM Sans title (weight 800, tight letter-spacing) (`.cover-title`, one style, no italic word), the document kind (`.cover-kind`, for example "White paper") and a 2 to 3 sentence abstract (`.cover-abstract`); under the card, organisation and website on the left, series and date on the right (`.cover-foot`, lines split with `<br>`, never joined by dots). No eyebrow above the title. On screen the same cover becomes the split hero: add `p.hero-acts` after the abstract (`a.btn` to the first content section, `a.btn-2` to the most useful later section) and, as the last child of the cover, `figure.hero-fig` with up to three `.hero-tile` (`.ht-1`, `.ht-2`, `.ht-3`, each with a `.tone-*`): `.hero-tile-t` title (a `<span>` for a short value), `.hero-tile-d` line, or a `dl` of label and value pairs, then a `figcaption`. Fill the tiles with the document's strongest real facts (key numbers, a specimen, a definition); never invent them. Both exist only on screen. The cover has no band and no footer.
2. **Section page shell** (every other page): `header.band` with `.band-t` (section name, sentence case; an `h2` on sections outside a part, an `h3` inside a part, a `span` on continuation pages) and `.band-n` (two-digit section number), then `.content` with the blocks, then `footer.foot` with "Document title · Year". The page number is added automatically and counts the cover as page 1.
3. **Contents** (sample page 2): `ol.toc` rows, each `<li><a href="#sNN">` holding section number, title, a short description and page number, followed by an "About this paper" panel. Every link target must exist (`data-badlinks` must be 0).
4. **Executive summary** (sample page 3): a 2 × 2 grid of stat tiles beside a horizontal bar chart, then a table beside a text panel that ends in a bold `.key` finding, then a dark pull quote.
5. **Text page** (sample page 4): a `.lead` paragraph, two-column prose (`.prose.cols-2` with `.h3` subheads, paragraphs, lists and inline `code`), a small chart or panel, a config block beside a terminal block, and a `.note` summary. Use this for narrative sections; the reference templates have no long prose, so this page keeps the same components around the text.
6. **Landscape page** (sample page 5): text panel and figure on the left, line chart on the right, then a full-width table with a highlighted row, a note, and a row of three stats.
7. **Model page** (sample page 6): a centred panel with a big arrow chain (`.big-line`) beside stacked cards, a dark process flow (`.flow.dark`), a row of four centred cards, then a table with status pills beside a dark checklist panel.
8. **Metrics page** (sample page 7): four stat tiles, a line chart beside a column chart, three cards (success factors, quick wins, common mistakes) and a dark banner.
9. **Roadmap page** (sample page 8): trend list panel beside a priority bar chart, a phased flow (`.flow.phases`, Now / Next / Later), three time-horizon cards, a status table and a best-practice note.
10. **Conclusion page** (sample page 9): a large DM Sans closing statement (`.closing-h`), a centred summary panel, numbered takeaways (`ol.steps`) beside a quote, a references table and a closing banner.

## Screen structure (web view)

The print pages stay as they are; the web view adds a few wrappers and elements that print and `?view=pages` hide.

```
body
├─ header.topbar            a.wordmark href="#top" (the title); the script adds the Chapters button
├─ main.doc
│  ├─ section.part.part-hero#top    the cover page (hero on screen)
│  ├─ section.part.part-map         the contents page
│  ├─ section.part (×2 to 4)        header.part-head + the pages of one group of sections
│  └─ section.part.part-close       the last section, on grey paper
└─ footer.site-foot         colophon: title and edition, "Back to the top", "A4 pages for print"
```

- **Part bands** group 2 to 4 sections that belong together: `<section class="part" aria-labelledby="part-1"><header class="part-head"><h2 id="part-1">Short part name</h2><p>One sentence on what the part covers.<small>Sections 02 to 04</small></p></header>` then its pages. Short documents (5 sections or fewer) can skip part bands and put all section pages in one `section.part` with no `part-head`. Every page sits inside exactly one part.
- **Heading levels**: the h1 is the cover title; part names are h2; band titles are h2 outside a part and h3 inside one; `.h2` subheads inside a section are `h4`.
- **Colophon**: `<footer class="site-foot"><p><span><b>Title</b>. Kind, organisation, date, edition.</span></p><p><a href="#top">Back to the top</a><a href="?view=pages">A4 pages for print</a></p></footer>`.
- **Screen scale**: the web view sets `zoom: 0.85` on the body; do not change it per document.
- **Inner blocks on screen**: cards, stats, panels, notes and banners are soft tiles (tone tint about 8%, 8 px corners, no border, no top or left line); card icons are hidden on screen; tables have a 1 px rounded frame, a light header row and thin row lines.

## Components

- **Layout**: `.row` two equal columns (`.c3`, `.c4`, `.c5`, `.wide-l` 3:2, `.wide-r` 2:3, `.top` to stop equal heights), `.stack` vertical group, `.center`, `.content.spread` to share spare height between blocks.
- **Type**: `.h2`, `.h3`, `.lead`, `.muted`, `.small`, `em` for emphasis in body text only (never one italic word inside a heading; headings are one style), `.prose`, `.cols-2`.
- **Panels**: `.panel` (`.tint`, `.dark`, `.center`, `.mid` to centre vertically) with `.panel-t` title and `.key` bold accent line, `.big-line` arrow chain with `<span class="arr">→</span>`, `.quote` (`<p>` + `<cite>`), `.banner` (`<b>` for the accent words), `.note` (soft orange-tint callout, `<b>` for accent words).
- **Lists**: `ul.ticks` mint check circles, `ol.steps` numbered circles, plain `ul`/`ol` inside `.prose` or `.panel`.
- **Stats**: `.stat` is a tile tinted in its tone, with `.stat-v` (big number in the tone's -ink), `.stat-k` (short caps label in the same colour) and optional `.stat-d` (detail line). `.stat.hl` makes the one featured number a solid base-colour tile with white text; use it at most once per row.
- **Cards**: `.card` is tinted in its tone and starts with an icon circle: `<div class="card-icon"><svg class="ico" aria-hidden="true"><use href="#i-NAME"/></svg></div>`, then `.card-t` and `.card-d`. `.card.hl` is a stronger tint. `.card.row-icon` puts the icon beside the title and text, which saves height in stacked cards or full pages. Pick an icon that matches the meaning. The icon sheet (`<svg class="sprite">` right after `<body>`) holds `bolt shield layers users chart trend search eye chat server database globe cube cash flag check alert`; copy it from the sample and add a `<symbol>` (24 × 24, stroke `currentColor`, outline style) for any other icon.
- **Process flows**: `.flow` with `span.step` items (numbered circles and arrows are automatic; `.dark` for the gray version, `.phases` for "<b>Now:</b> text" steps, optional `span.flow-cap` caption).
- **Tables**: `table.data` with `thead`; `tr.hl` highlighted row, `.num` right-aligned numbers, `.pill` status marks; `.cap` caption under a table or chart.
- **Charts** (all with a `.chart-t` title, units in a `<span>`):
  - Horizontal bars: `.hbars` > `.hbar` with `style="--v:72%"` (value ÷ axis max), `.hbar-k` label, `.hbar-track > .hbar-fill`, `.hbar-v` value. Set `--hbar-k` on `.hbars` to change the label column width.
  - Columns: `.vbars` (`style="--h:60mm"`) > `.vbar` with `--v`, holding `.vbar-col > .vbar-v`; labels go in a following `.vbars-x` with one `span` per column.
  - Line chart: `.lc` (`style="--lc-h:60mm"`) holding `.lc-y` (axis labels top to bottom), `.lc-plot` with an SVG `viewBox="0 0 100 100" preserveAspectRatio="none"` (a `g.lc-grid` of lines, then one `g.lc-s.tone-*` per series with `.lc-line`, optional `.lc-area`, and `.lc-pts` written as `M x,y h0` per point), and `.lc-x` (labels, evenly spaced). Coordinates: x runs 0 to 100 across evenly spaced labels; y = 100 − (value − axis min) ÷ (axis max − axis min) × 100. Add `.lc-legend` with one `span.tone-*` per series.
- **Figures**: `figure.figure` with an `<img>` (or an inline SVG illustration) and `figcaption`; `--fig-h` sets the height, and images are cropped to fill it with rounded corners. Use the user's own images. When there are none, draw a simple SVG illustration in palette colours or leave the figure out; never use fake stock photos or images of real people.
- **Code and terminal blocks**: `<div class="code"><span class="lang">bash</span><pre>…</pre></div>`. `.lang` is a short label shown in caps (language, or language · purpose, like `yaml · tag policy`). Inside `<pre>` mark parts with spans: `.k` keyword or key, `.c` comment, `.hl` the one value to notice, `.ok` success output, `.err` error output. For a terminal block, start each command line with `<span class="p">$ </span>` and wrap output in `.out` (or `.ok` / `.err`); the Copy button then copies only the commands (and their `\` continuation lines), never the prompts or output. The script adds the Copy button; do not write one. Escape `<`, `>` and `&` inside `<pre>` as `&lt;`, `&gt;` and `&amp;`. Use code blocks for commands, config and output the reader will copy or compare, never for ordinary text. Put two short blocks side by side in a `.row` (config beside the command that uses it), or one block full width for longer lines.
- **Inline code and links**: `<code>` for commands, file names, keys and values inside sentences (it, and links, switch to white on dark panels, quotes, banners, dark flows, the featured stat and table headers). Links inside `.content` get the accent colour with a soft underline.
- **Web extras** (automatic, nothing to write): the reading progress bar, hover lift on cards and stats, hover tint on table rows, smooth scrolling to anchors. They exist only in the web view; print and `?view=pages` stay plain.
- **Tones**: `.tone-cycle`, `.tone-base`, `.tone-orange`, `.tone-grape`, `.tone-mint`, `.tone-gray`, `.tone-ink`.

## Fit guide (A4 content area is about 182 × 245 mm)

Rough heights to plan a page: band and footer are fixed; stat row 25 to 35 mm; a card row 35 to 45 mm; a table with 4 rows 40 mm; a chart 55 to 90 mm; a quote 35 to 45 mm; a banner or note 15 mm; a code block about 12 mm plus 4.8 mm per line; gaps 6 mm. Limits per block: tables up to 8 rows and 5 columns; up to 7 bars, 8 columns or 2 to 3 line series with up to 8 points; 3 to 6 flow steps; card and stat rows of 2 to 5 items; panel text up to about 90 words; code blocks up to about 15 lines, with lines up to about 45 characters in a half-width column or 90 at full width (longer lines wrap in print, so each extra wrap adds a line). Keep labels short so table columns and stat labels do not break into one word per line.

## Writing rules

- Each page opens with its main point. Put the single most important sentence of a section in a `.key` line, `.note` or `.banner`, not buried in a paragraph.
- Band titles are 1 to 5 words. Card titles are 1 to 4 words. Stat labels are 2 to 6 words.
- Stat values carry their unit (`$4.2M`, `-18%`, `3.1x`). Every chart title says what is measured and the unit.
- Quotes need a real attribution from the user's material; otherwise attribute them to the document itself ("Closing note, 2026") or use a `.banner` instead.
- Keep body text left-aligned (no justified text) and in sentence case. No spaced or tracked capitals anywhere: labels, captions, table heads, stat labels and flow steps are sentence case. No eyebrow line above a heading. Never join meta items with middle dots; use a comma, a line break or two spans.
