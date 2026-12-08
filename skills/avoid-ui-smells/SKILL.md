---
name: avoid-ui-smells
description: "Restraint rules for every HTML Claude generates (pages, web apps, slides, reports, artifacts, dashboards, explainers, emails, inline HTML/SVG): every flourish must show state or hierarchy, copy is plain and about the user's task, no eyebrows, fake badges, purple/aurora gradients, card nesting, emoji headings or the cream-serif-terracotta look, plus a checklist to run before calling a page done. Load before writing, editing or restyling any HTML, alongside any other HTML or design skill."
---

# Avoid UI smells

Rules for any HTML Claude makes, so the result reads as designed by a person who cared about the user, not as the statistical average of template sites. They come from the user's guide "LLM UI Smells & How to Avoid Them".

Use them together with whatever other skill shapes the page (nice-palette, nice-document, nice-presentation, arch-flow-explainer, hallmark, dataviz and so on): those choose the colours and layout system, this one decides what is allowed onto the page. Where another skill's instruction would create one of the smells below, this skill wins, and you say so when you hand the page over.

## The one test

Every animation, gradient, border, shadow, badge, icon, label and sentence has to do one of three jobs: show the user **what this is**, **where they are**, or **what to do next** (including a real change of state). If it does none of them, cut it. "It looked too plain without it" is not a reason. A design choice that only shows that its maker knew how to make it goes.

The reasons behind the smells help with cases not listed here:

- Unconstrained, a model drifts to the average of generic Tailwind, Dribbble and tutorial pages: purple gradients, rounded cards, three-column feature grids.
- Models were rewarded for output that looks high-effort at a glance, so they add badges, glow and slogans that a hasty reviewer likes and a real user has to read past.
- A model mixes up what it was told (stack, constraints, the brief) with what the user needs to read, and puts the former on the page.

## What to produce instead

**Section labels.** A heading alone names a section. Use monospace, uppercase, letter-spaced or numbered labels only for things that really are codes: serial numbers, terminal output, keyboard keys. Keep `01 —`, `// SYSTEM STATUS`, `MODULE 02` and similar eyebrows off headings and cards. Section numbers are fine where the reader navigates by them (a numbered report or agenda); set them in the body font, not as a mono tag.

**Copy about the user's task, not the build.** Read every string as the person using the page. Leave out the stack, the architecture and the prompt: no "built with", "runs locally in your browser", "real services, no mocks", the client brief's slogan, or database field names turned into button labels. Describe state in the user's terms ("Checking your file" rather than "Your upload is in the queue"). A privacy or offline promise belongs on the page only when the user would choose differently because of it, and then once, near the action it affects.

**Badges only for exceptions.** A badge or status pill marks a state the user must notice because it is not the normal one: `Disconnected`, `Error`, `Syncing (3 left)`, `Overdue`. A normal, permanent state (logged in, active, verified internal app, a static page) gets no badge. Animate a badge only while a real background process is running, and stop when it ends. No fake telemetry: no `LIVE`, `SYSTEM READY`, radar dots or invented uptime numbers on pages that do not measure them.

**Grounded colour.** High-contrast neutrals plus one deliberate accent, or the palette a colour skill gives. Use flat, solid colour; use a gradient only when it encodes something (a data scale, a real light source in an illustration). No indigo or violet primary (`#6366f1`, `#8b5cf6` and their neighbours) unless the user or brand asks for it, no 135° diagonal gradients, no blurred aurora blobs or glowing orbs behind content, no glassmorphism blur panels.

**Space before boxes.** Separate content with whitespace, type size and weight, and a thin divider rule where needed. Make the primary content large and let secondary details be compact, so the layout has a clear first place to look; an asymmetric layout is fine. Put a border or card around something only when it is a distinct object the user acts on (a selectable item, a draggable tile, a modal). Never a card inside a card. No notched or pill "fingernail" tabs sticking out of card edges. A grid of twelve identical rounded bordered cards is a sign the hierarchy is missing.

**Icons that mean something.** No emoji in headings, buttons, navigation, labels or bullet points. If an action or navigation item needs an icon, use one consistent single-weight set (for example inline SVG in the style of Lucide, Phosphor or Heroicons) in one colour, and only where the icon is quicker to read than the word or is the standard symbol (search, close, menu, download). A plain tick or cross in a check list is fine.

**Literal, humble copy.** Write functional nouns and verbs that say what the screen does: "Assign bugs, track progress, and ship updates", not "Supercharge your team's velocity". Headings are names ("Projects", "Open tasks"), not greetings or pitches. Avoid elevate, supercharge, unleash, streamline, empower, unlock, transform, seamless, cutting-edge, intuitive, next-generation, and the "It's not just X, it's Y" formula. One line of text where one line is enough: a login screen says what it is and asks for the login. Name buttons so they need no helper sentence, and do not add a hint that repeats the button. A disabled button keeps its action name ("Import"); explain why it is disabled nearby only if that is not obvious.

**A look that fits the subject.** Avoiding purple must not swing to the other stock look: warm cream or oatmeal paper backgrounds (`#FBF9F5` and similar), high-contrast editorial serifs (Playfair, Fraunces, Cormorant, Instrument Serif and the like) for headings or big numbers, editorial serif paired with JetBrains Mono, terracotta, clay or sage accents, and `//` on headings. Pick type and colour from the medium and the domain: an inventory tracker looks like a precise work tool, a report looks like a clear report. Use a sans-serif such as DM Sans, Inter or the system UI stack unless the domain calls for something else, and get contrast from weight and size.

**Motion with a motive.** Animate only to show a change the user caused or must follow: an item moving where it was dropped, a panel opening from its button, progress. No parallax, no scroll-triggered fade-ins on every block, no animated gradient borders, no hover lifts on things that are not clickable. Respect `prefers-reduced-motion`.

## Before you call the page done

Read the finished HTML (and look at it, if a browser or screenshot tool is available) and check each row. Fix every failure, then check again. Mention any rule you broke on purpose, and why, in the hand-over message.

| Check | Pass | Fail |
|---|---|---|
| Motivation | Every animation, gradient, shadow and border shows state or hierarchy. | Added because the page looked plain. |
| Eyebrows | Mono, uppercase or numbered tags only on real codes, serials or terminal output. | `01 // OVERVIEW - ACTIVE` above a heading. |
| Telemetry | Badges and pills only for non-default, changing or critical states; animated only while a real process runs. | Pulsing dots on static content, `Verified` on an internal app, `LIVE` on a static page. |
| Leakage | Copy talks about the user's task. | Stack, architecture, prompt or brief text, raw field names in labels. |
| Copy voice | Plain nouns and verbs; headings are names; no helper text that repeats a button. | Elevate, unleash, supercharge, seamless, intuitive; slogans; greetings. |
| Containers | Whitespace and type contrast carry the layout; cards only for real objects; no nesting. | Card in card; rows of identical bordered cards; fingernail tabs. |
| Iconography | No emoji in UI; one consistent icon set, used only where it helps. | ✨ 🚀 🔥 💡 on headings, buttons or bullets. |
| Colour | Neutrals plus a deliberate accent or the colour skill's palette; flat fills. | Indigo/violet primary by default, diagonal gradients, aurora blobs, glass blur. |
| Second-order look | Type and colour fit the domain. | Cream paper, editorial serif headings or numbers, terracotta, clay or sage, `//` headings. |
