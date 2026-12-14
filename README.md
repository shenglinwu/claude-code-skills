# claude-code-skills

Personal Claude Code skills and output styles, kept in one repository so they can be versioned and copied to a new machine.

A **skill** is a folder of instructions that Claude Code loads when the task matches. An **output style** changes how Claude writes its replies to you. Neither is program code. Both are Markdown files that Claude reads.

## What is in here

| Folder | Name | What it does |
| --- | --- | --- |
| `skills/avoid-ui-smells/` | avoid-ui-smells | Rules that keep any HTML Claude makes plain and purposeful: no decoration that does not show state or order, no hype words, no emoji headings, no fake status badges, no purple glow or cream-and-serif look. Ends with a checklist Claude runs before it calls a page done. Your global `CLAUDE.md` tells Claude to load it for every HTML task. |
| `skills/arch-flow-explainer/` | arch-flow-explainer | Draws system architecture and call flows as a single self-contained HTML file with an inline SVG picture. |
| `skills/cortex-palette/` | cortex-palette The older brand colors (Cortex Blue plus named accents). Used only when you ask for Cortex colors by name. `sl-palette` is the default. |
| `skills/daily-briefing/` | daily-briefing | Reads a list of news feeds, picks 40 tech items from the past 24 hours, summarizes and translates them, and builds one HTML page with the source links. It can also publish that page to Vercel. |
| `skills/elis/` | elis (explain like I am a student) | Explains a technical topic to an engineer who is new to it, in plain words but with the real technical terms. It teaches like a short training course: the idea before each command, what each step does and why, what you should see, and a recap at the end. Writes a tutorial document with `sl-document` by default, or a slide deck with `sl-presentation` when you ask for a presentation. A different document type or skill you name wins. Before it builds any of these, it runs the `humanizer` skill (English) or the `humanizer-zh-tw` skill (Traditional Chinese) so the text sounds natural. Those two skills are separate plugins, not part of this repository. |
| `skills/sl-document/` | sl-document | Builds polished A4 documents (white papers, reports, briefs) as one HTML file. On screen it is one long web page with a linked contents list and a contents sidebar that stays in view. A PDF with A4 pages is optional and made only when asked. Uses the sl-palette base color plus orange, grape and mint only, with red kept for problem tags. Ships with a 9-page sample and a small color script. |
| `skills/sl-palette/` | sl-palette | The default colors for any HTML Claude builds. The default palette is `galaxy`: a slate base color (`#324856`) with ochre, plum and green side colors. You can pick another named palette: `blue-green` (the old default, with mint, orange, cinnabar, gold, grape, amber-brown and gray), `steel-blue`, or `natural` (gray-blue base with amber, mauve, green). |
| `skills/sl-presentation/` | sl-presentation | Builds colorful 16:9 HTML slide decks in the sl-palette colors. Takes an optional base color or palette name (such as `galaxy` or `natural`), and ships with three sample decks and a small color script. |
| `skills/prompt-clarity/` | prompt-clarity (`pc`) | Rewrites only the unclear wording of your prompt, then asks whether to run it. |
| `skills/prompt-optimization/` | prompt-optimization (`po`) | Does a fuller prompt rewrite (success criteria, structure, scope), then asks whether to run it. |
| `skills/summarize-to-onenote/` | summarize-to-onenote | Reads an article from a link, writes an `elis`-style summary, and saves it as a new OneNote page (Shenglin Notebook, Summary section by default). Aptos for normal text, Microsoft JhengHei for Chinese letters, Maple Mono NF CN for code, fixed paragraph and heading spacing. Its scripts apply the fonts and spacing and then check the saved page. Needs the OneNote (Microsoft 365) MCP server. |
| `output-styles/plain/` | Plain | Makes Claude answer in simple, short, everyday English for a non-native reader. |
| `output-styles/eli5/` | eli5 | Makes Claude explain everything as if you know nothing about the topic, with big pictures and very few words. |

The older folders have their own `README.md` with the details. For `daily-briefing`, `elis`, `sl-document`, `sl-palette`, `sl-presentation`, and `summarize-to-onenote`, the `SKILL.md` file is the only documentation so far.

## How the pieces fit together

```
                    ┌──────────────────────┐
  you type a task → │  Claude Code session │
                    └───────────┬──────────┘
                                │
        ┌───────────────────────┼────────────────────────┐
        │                       │                        │
   Plain or eli5          prompt-clarity /          arch-flow-explainer
   style (how replies     prompt-optimization       (builds the HTML
   are written)           (rewrite the task          diagram)
                           before running it)              │
                                                           │ takes its
                                                           │ colors from
                                                           ▼
                                                     sl-palette
                                                           ▲
   sl-presentation ── takes its colors from ─────────────┤
   sl-document ────── takes its colors from ─────────────┘
   cortex-palette ── only when you ask for Cortex colors
   elis ──▶ humanizer ── document by default ──▶ sl-document
                     └── presentation ─────────▶ sl-presentation
   daily-briefing ── works on its own, can publish to Vercel
   summarize-to-onenote ── writes with elis rules ──▶ OneNote page
```

An output style is always on once you select it, and only one style is active at a time. The two prompt skills run only when you ask for them. The `sl-palette` skill is the default color source for anything visual. `sl-presentation` and `sl-document` take their colors from it (galaxy by default). `arch-flow-explainer` uses its blue-green colors, because diagrams need more colors than galaxy has. The presentation and document skills use only four of its colors (the base color plus orange, grape and mint), with red kept for problem tags. The older `cortex-palette` starts only when you ask for Cortex colors by name.

## Install

There are two ways. Use one of them, not both: with both, every skill shows up twice and the style checklist is sent twice.

### As a plugin (recommended)

This repository is also a plugin marketplace, which is a list of plugins that Claude Code can install from. It lists one plugin, `sl-skills`, that holds all the skills, both output styles, and the hook that sends the active style's checklist. Run this on the new machine:

```bash
claude plugin marketplace add shenglinwu/claude-code-skills
claude plugin install sl-skills@sl-skills
```

Inside a Claude Code session, `/plugin marketplace add shenglinwu/claude-code-skills` and `/plugin install sl-skills@sl-skills` do the same. To try a local checkout instead of GitHub, give its folder path to `marketplace add`.

Then start a new session and pick eli5 or Plain in `/config` to turn a writing style on. The hook needs `jq`, a small program for reading JSON, so install it if `jq --version` fails.

A style from a plugin has the plugin name in front, so the styles are named `sl-skills:eli5` and `sl-skills:Plain`. `/config` saves the right name for you. To turn a style on for every session, put the full name in `~/.claude/settings.json`:

```json
{
  "outputStyle": "sl-skills:eli5"
}
```

A plain `"outputStyle": "eli5"` matches no style when the plugin is installed, so Claude Code uses its default style.

If this machine had the install by hand before, remove it, or every skill loads twice and the checklist is sent twice:

1. Delete the links in `~/.claude/skills`, `~/.claude/output-styles` and `~/.claude/hooks` that point into this repository.
2. Remove the `UserPromptSubmit` entry that runs `style-reminder.sh` from `~/.claude/settings.json`. The plugin runs the hook now.
3. Change `"outputStyle": "eli5"` to `"outputStyle": "sl-skills:eli5"` (or `"Plain"` to `"sl-skills:Plain"`).

Plugin skills carry the plugin name in front, such as `/sl-skills:elis`. To get later changes from this repository:

```bash
claude plugin marketplace update sl-skills
claude plugin update sl-skills@sl-skills
```

The plugin has no version number, so every new commit counts as a new version.

| File | What it does |
| --- | --- |
| `.claude-plugin/marketplace.json` | Makes this repository a marketplace named `sl-skills` with one plugin in it, found at the repository root. |
| `.claude-plugin/plugin.json` | Describes the plugin. Skills come from `skills/` by default; the two style files are listed by path. |
| `hooks/hooks.json` | Runs `output-styles/eli5/hooks/style-reminder.sh` before every reply, from wherever the plugin is installed. |

### By hand

Claude Code reads skills and output styles from your home configuration folder, which is `~/.claude`. This repository is the source, and you copy or link the files there.

```bash
# skills: one folder per skill
ln -s "$PWD/skills/arch-flow-explainer"  ~/.claude/skills/arch-flow-explainer
ln -s "$PWD/skills/avoid-ui-smells"      ~/.claude/skills/avoid-ui-smells
ln -s "$PWD/skills/cortex-palette"       ~/.claude/skills/cortex-palette
ln -s "$PWD/skills/daily-briefing"       ~/.claude/skills/daily-briefing
ln -s "$PWD/skills/elis"                 ~/.claude/skills/elis
ln -s "$PWD/skills/sl-document"        ~/.claude/skills/sl-document
ln -s "$PWD/skills/sl-palette"         ~/.claude/skills/sl-palette
ln -s "$PWD/skills/sl-presentation"    ~/.claude/skills/sl-presentation
ln -s "$PWD/skills/prompt-clarity"       ~/.claude/skills/prompt-clarity
ln -s "$PWD/skills/prompt-optimization"  ~/.claude/skills/prompt-optimization
ln -s "$PWD/skills/summarize-to-onenote" ~/.claude/skills/summarize-to-onenote

# output styles: the file itself, not the folder
ln -s "$PWD/output-styles/plain/Plain.md" ~/.claude/output-styles/Plain.md
ln -s "$PWD/output-styles/eli5/eli5.md"   ~/.claude/output-styles/eli5.md

# the checklists and the hook script that sends the active style's checklist
ln -s "$PWD/output-styles/plain/hooks/plain-reminder.txt" ~/.claude/hooks/plain-reminder.txt
ln -s "$PWD/output-styles/eli5/hooks/eli5-reminder.txt"   ~/.claude/hooks/eli5-reminder.txt
ln -s "$PWD/output-styles/eli5/hooks/style-reminder.sh"   ~/.claude/hooks/style-reminder.sh
```

Use `cp -r` instead of `ln -s` if you prefer real copies over links. After that, start a new Claude Code session so the files are picked up, and pick Plain or eli5 in `/config` once to turn a writing style on.

Both styles share one hook entry in `~/.claude/settings.json`. See `output-styles/eli5/README.md` for the exact block to merge in and for how the script picks the right checklist.

## Machine-specific paths to check

Some skills contain absolute paths that only exist on the author's machine. Fix them after copying to a new computer, or the skill will fail at that step.

| File | Path inside it | What it is for |
| --- | --- | --- |
| `skills/prompt-clarity/SKILL.md` | `/mnt/c/Program Files/Vim/vim92/gvim.exe` | The editor opened by the "Edit for next prompt" choice. |
| `skills/prompt-optimization/SKILL.md` | `/mnt/c/Program Files/Vim/vim92/gvim.exe` | Same editor, same choice. |
| `output-styles/plain/hooks/settings.json` | `/root/.claude/hooks/style-reminder.sh` | The hook script that injects the active style's checklist before every reply. Only for the install by hand; the plugin finds the script itself. |
| `skills/daily-briefing/briefing-config.md` | Vercel project `daily-briefing` and `https://daily-briefing-puce.vercel.app` | Where the finished page is published. The first run copies this file into the working folder; set your own project there, or set "Publish to Vercel" to no. |
| `skills/summarize-to-onenote/SKILL.md` | OneNote notebook `Shenglin Notebook`, section `Summary` | Where new summary pages go. Change the defaults table, or name another notebook and section when you run it. |
| `skills/daily-briefing/news-sources.lst` | `web-proxy-smoky.vercel.app` | The author's own feed proxy. The end of `SKILL.md` shows how to deploy your own. |

The Vim path is a Windows program reached from WSL, which is Linux running inside Windows. On a plain Linux or Mac machine, replace it with your own editor command.

## Repository layout

```
claude-code-skills/
├── README.md                       ← you are here
├── .claude-plugin/
│   ├── marketplace.json            ← makes the repo a plugin marketplace
│   └── plugin.json                 ← the sl-skills plugin
├── hooks/
│   └── hooks.json                  ← plugin hook: runs style-reminder.sh
├── output-styles/
│   ├── plain/
│   │   ├── README.md
│   │   ├── Plain.md                ← the style itself
│   │   └── hooks/
│   │       ├── settings.json       ← sample ~/.claude/settings.json
│   │       └── plain-reminder.txt  ← checklist sent while Plain is active
│   └── eli5/
│       ├── README.md
│       ├── eli5.md                 ← the style itself
│       └── hooks/
│           ├── eli5-reminder.txt   ← checklist sent while eli5 is active
│           └── style-reminder.sh   ← hook script shared by both styles
└── skills/
    ├── avoid-ui-smells/
    │   └── SKILL.md
    ├── arch-flow-explainer/
    │   ├── README.md
    │   ├── SKILL.md
    │   ├── references/             ← styling, topology, sequence guides
    │   └── assets/                 ← two complete example HTML diagrams
    ├── cortex-palette/
    │   ├── README.md
    │   └── SKILL.md
    ├── daily-briefing/
    │   ├── SKILL.md
    │   ├── news-sources.lst        ← starter feed list, copied on first run
    │   └── briefing-config.md      ← starter settings, copied on first run
    ├── elis/
    │   └── SKILL.md
    ├── sl-document/
    │   ├── SKILL.md
    │   ├── palette.py              ← makes document colors from one base color
    │   └── sl-document-sample.html  ← 9-page sample, source of the CSS
    ├── sl-palette/
    │   └── SKILL.md
    ├── sl-presentation/
    │   ├── SKILL.md
    │   ├── palette.py              ← makes deck colors from one base color
    │   └── sl-presentation-sample*.html  ← three sample decks
    ├── prompt-clarity/
    │   ├── README.md
    │   ├── SKILL.md
    │   └── clarity-prompt.md       ← instructions read by the subagent
    ├── prompt-optimization/
    │   ├── README.md
    │   └── SKILL.md
    └── summarize-to-onenote/
        ├── SKILL.md
        └── scripts/
            ├── fonts.py            ← the font and spacing rules in one place
            ├── style_page.py       ← adds fonts and spacing to a plain summary
            ├── check_page.py       ← checks a saved page against the rules
            └── restyle_page.py     ← fixes an existing page when a rule changes
```

## How a skill is written

Every `SKILL.md` starts with a small header block between two `---` lines. Claude reads the `description` to decide whether the skill applies to what you asked.

```markdown
---
name: cortex-palette
description: When to use this skill, written so Claude can match it to a request.
---

The instructions Claude follows once the skill is loaded.
```

Skills that describe a habit rather than a command, such as `sl-palette`, are meant to start on their own and are never typed. `cortex-palette` starts only when you name it in a request. The two prompt skills and `elis` are meant to be typed with a slash.

One detail to know: in this session Claude Code lists a skill under its **folder** name, not the `name:` field in the header. The two prompt skills set `name: pc` and `name: po` but sit in folders called `prompt-clarity` and `prompt-optimization`. If typing `/pc` does not find the skill, type `/prompt-clarity` instead, or rename the folder to match the header.
