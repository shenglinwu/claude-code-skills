---
name: summarize-to-onenote
description: Read a web article from a link, write an /elis-style summary, and save it as a new OneNote page (default Shenglin Notebook, Summary section) with the user's fonts and spacing. Use for /summarize-to-onenote <url>, or "summarize this link to OneNote", "save a summary of <url> in OneNote".
argument-hint: "<url> [notebook=<name>] [section=<name>] [language=<language>]"
---

# summarize-to-onenote

Input: $ARGUMENTS

Turn one article link into one OneNote page. If no URL is given, ask for one and stop.

## Defaults

| Setting | Default | Override |
|---|---|---|
| Notebook | `Shenglin Notebook` | `notebook=<name>` or the user's words |
| Section | `Summary` | `section=<name>` or the user's words |
| Language | Traditional Chinese, with words people commonly use in Taiwan (記憶體, 最佳化, 預設, 程式, 資料, 品質, 使用者 ...) | `language=<language>` or the user's words |
| Pictures | None. Use OneNote tables for comparisons and step lists | user asks for images |

Technical terms stay in English in every language (elis rule).

## Formatting rules (the user's standing rules)

| Element | Font | Space before / after |
|---|---|---|
| Normal text | Aptos | at least 3 pt / 3 pt (p, li, td) |
| Chinese letters and full-width punctuation | Microsoft JhengHei | same as its paragraph |
| Code, commands, parameter names | 'Maple Mono NF CN' 10pt (keep it even for Chinese inside code) | same as its paragraph |
| Heading 1, Heading 2 | Aptos / JhengHei | 18 pt / 9 pt |
| Heading 3, Heading 4 | Aptos / JhengHei | 9 pt / 6 pt |
| Tables | lines shown: `<table border="1">` (a CSS border is dropped by OneNote and the lines are hidden) | cells as normal text |

`scripts/style_page.py` applies all of these. Do not hand-write the inline styles.

### OneNote quirks the scripts work around

These were tested on live pages. Do not undo them in the scripts.

| OneNote does this | So the scripts do this |
|---|---|
| Hides table lines unless the `<table>` has `border="1"` | `style_page.py` writes `border="1"`; `check_page.py` flags `border:0px`; `restyle_page.py` turns lines back on |
| Drops the style of the first run after `<br />` (code font, bold, italic) | A newline after every `<br />` becomes a throwaway space run that takes the loss |
| Moves the style of an item that holds a sub-list onto an inner `<p>` | `check_page.py` accepts it when that `<p>` has the spacing; `restyle_page.py` leaves it alone |
| Loses spacing and fonts, or splits the list, when one `<li>` (or the `<p>` in it) is replaced | `restyle_page.py` replaces whole lists and tables only |
| Deletes the element just before a list when the list is replaced, if that element's id number is higher than the list's | `restyle_page.py` sends that element and the list together in one command |

## Steps

1. **Read the article.** Call the `web-fetch` agent with the full URL. Ask it for a faithful outline: exact title, author, date, every section heading in order, the main points, key terms (original wording plus any English term), all numbers, tables, step lists, and short code quoted verbatim, and which parts failed to load. If the page cannot be read, or part of it is missing, tell the user. Do not fill gaps with guesses.

2. **Load the elis rules.** Invoke the `elis` skill for its writing rules (plain words around real technical terms, a short definition at first use, no everyday-life analogies, each section opens with a sentence linking it to the one before, explain every table in words). The output type here is a OneNote page, not the nice-document HTML page, because the user named OneNote.

3. **Write the summary as plain HTML** in the scratchpad, for example `<scratchpad>/summary.html`. Use only: `<title>`, `h1`-`h4`, `p`, `ul`/`ol`/`li`, `table`/`tr`/`th`/`td`, `b`/`strong`, `i`/`em`, `a href`, `code`, `pre`. No `style` attributes. Content shape:
   - `<title>`: the article's topic in the page language, ending with （摘要） (or "(Summary)" in English).
   - First `p`: source link with the original title, the site, the author and the date.
   - Second `p`: a bold one-sentence key point, plus a note that the numbers are the author's claims when the article gives unsourced figures.
   - Then one `h2` per article section (numbered `1.`, `2.` ...), `h3` for subsections, following the article's order.
   - Tables for every comparison, parameter list, or step list in the article.
   - Mark the author's performance numbers as the author's ("作者表示 ...").

4. **Style it.** Run:
   `python3 -I ~/.claude/skills/summarize-to-onenote/scripts/style_page.py <scratchpad>/summary.html <scratchpad>/onenote.html`

5. **Find the section.** Load the OneNote tools with ToolSearch (`select:mcp__onenote__list-onenote-notebooks,mcp__onenote__list-onenote-notebook-sections,mcp__onenote__create-onenote-section-page,mcp__onenote__download-bytes-to-file,mcp__onenote__update-onenote-page-content`). List notebooks (`select=id,displayName`), match the notebook name, list its sections, match the section name. If either is missing, ask the user. Do not create one without their go-ahead.

6. **Create the page.** Call `create-onenote-section-page` with `onenoteSectionId` and `body: {"content": <the full text of onenote.html>}`. Keep the returned page `id` and both links (`oneNoteWebUrl`, `oneNoteClientUrl`).

7. **Verify.** Download the saved page and check it:
   - `download-bytes-to-file` with `target=/me/onenote/pages/<page-id>/content` and `outputPath=<scratchpad>/saved.html` (the file must not exist yet; use a new name each time).
   - `python3 -I ~/.claude/skills/summarize-to-onenote/scripts/check_page.py <scratchpad>/saved.html <scratchpad>/onenote.html`
     The second file is the one you sent. With it, the check also flags code that lost its font. It flags hidden table lines too.
   - If it reports problems, fix them in place: download again with `?includeIDs=true`, run `scripts/restyle_page.py <saved-with-ids.html> <cmds.json> <scratchpad>/onenote.html`, and send the commands to `update-onenote-page-content` in groups of about 16. Then download and check again, and compare the page text with onenote.html, so you know no heading or paragraph went missing.

8. **Report** to the user: page title, both links, and a short table of what the check confirmed (fonts, spacing, table lines). Say plainly if anything could not be read or did not stay in place. OneNote always sets the page base font to Calibri. Every run carries its own font, so only text the user types later starts in Calibri. Mention this once.

## Editing an existing page

If the user changes a formatting rule for a page that already exists, download it with `?includeIDs=true`, run `restyle_page.py` (add the first sent file as the third argument if you still have it, to restore lost code fonts), send the replace commands, and verify with `check_page.py`. The user may have edited the page by hand. Keep their edits and change only what the rule covers.
