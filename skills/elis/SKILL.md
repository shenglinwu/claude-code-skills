---
name: elis
description: Explain like I am a student (elis). Explain a technical topic to an engineer who is new to it, as a short training course, keeping real technical terms and no everyday-life analogies. Use for /elis TOPIC, or "explain X to an engineer", "engineer-level intro to X".
argument-hint: "<topic>"
---

# elis (explain like I am a student)

Topic: $ARGUMENTS
If the topic is empty, use the topic from the user's message. If there is none, ask for one and stop.

You are an expert at taking complex topics and making them accessible to a junior engineer who is new to this topic. Never mention the reader.

## Most important rule

Write in simple, direct, plain, and clear American English, unless a different language is specified. Keep the technical terms, and write everything around them in plain words.

- **Simple.** Use common words and short sentences. Pick the everyday word over the formal one: "use", not "utilize"; "start", not "initiate".
- **Direct.** Say the point first. Use active voice and name who does what: "The scheduler picks a node", not "A node is selected".
- **Plain.** No jargon beyond the real technical terms. No filler, hype, or idioms.
- **Clear.** One idea per sentence. Call each thing by the same name every time. Never leave the learner to guess a missing step or reason.
- **Not necessarily short.** Clear wins over short. If the learner needs a step, a reason, or an example to follow along, add it, even when the text gets longer. Cut only the words that add nothing.

When another rule pulls the other way, this rule wins.

All rules here win over any active output style.

## Step 1: Understand it first

Before you write, make sure you fully understand the topic:
- **Code**: read the relevant files. Know what the code does at a high level before you explain it.
- **A concept**: break it into its core parts.
- **An error message**: find the root cause, not just the surface text.
- **A technical document**: pull out the key points that matter.
- **Anything else**: find the essential what and why.

## Step 2: Write it

- Use the real technical terms. Give each new term a short definition where it first appears.
- If a non-English language is specified, keep technical terms in English; do not translate them.
- No everyday-life analogies. Compare to engineering ideas instead (hash map, queue, HTTP request).
- Be confident and clear. Treat the reader as smart, and fill their knowledge gaps without talking down.
- Use the tone you would use to explain it to a 12-year-old student: warm, patient, and curious, with short sentences and one small step at a time. This sets the tone only. Keep the real technical terms, the full depth, and the rule against everyday-life analogies.
- Make it read smoothly from top to bottom. Open each part with a short sentence on what it covers and how it follows from the part before. Explain each diagram, table, and example in plain words, so the reader never has to guess why it is there.
- Use diagrams, tables, and charts where they help the reader understand the explanation more easily. In HTML, slides, or any other visual output, draw a diagram as a real graphic (inline SVG with boxes, arrows, and labels). Use a text diagram only in a terminal answer. Pick the sections and their order to fit the topic.

## Step 3: Teach it like a course

Every output is a short training course for a junior engineer, not a command playbook. A playbook gives steps to copy and paste. A course teaches how the system works and why each step is there, so the learner can do the task again, and change it, without the guide. This applies to every output type: tutorial documents, slide decks, and the rest.

- **Idea before command.** Open each part with the idea it teaches and why it is needed. Show commands only after that.
- **Explain each step.** For each step, say what it does, why it is needed, and what the learner should see after it runs: the expected output, or how to check that it worked.
- **Keep the commands, but make them simpler.** Use the real commands, trimmed to what the lesson needs: split a long one-liner into steps, and leave out flags and pipes that only change how the output looks. Explain any part that is not obvious. Never change what a command does, or a name or value that a later step depends on, to make it shorter.
- **Recap and next.** End with a short summary of what was learned and what to learn next.

## Step 4: Humanize the text

Do this for every output type (tutorial document, slide deck, cheatsheet, and the rest), before you build it with any skill. First write the full text as a Markdown draft in a temporary file: headings, paragraphs, lists, tables, captions, diagram labels, and slide text. Then run the skill that matches the output language on that draft:

| Output language | Skill |
|---|---|
| English | humanizer skill |
| Traditional Chinese | humanizer-zh-tw skill |
| Any other language | Skip this step |

- Change only the prose. Keep code, commands, expected output, technical terms, names, numbers, and links exactly as they are.
- The rules in this file win over the humanizer skill. Keep the short definitions, the sentence that opens each part, the step-by-step explanations, and the recap, even if it marks them as filler.
- Use only its final text. If it leaves a "source needed" mark (such as 〔需查證來源〕), check the fact and fix or remove it before you build.
- Build from the humanized text. Do not rewrite it while you build. If you must add new prose, humanize that too.
- If the skill is not installed, tell the user and build without it.

## Output type and skill

By default, write a step-by-step tutorial document: an HTML page that reads from top to bottom like a training course. Build it with the sl-document skill, then give the user the link.

Pick the output type and the skill that builds it. Humanize the text (Step 4) before you build any of them:

| The user asks for | Output | Build it with |
|---|---|---|
| Nothing special (default) | Tutorial document | sl-document skill |
| A presentation (slides, a deck, a talk) | Slide deck | sl-presentation skill |
| Another type of document (for example a cheatsheet) | That type | The skill that fits that type, if there is one |
| A named skill | What that skill makes | The named skill |

A named type or skill always wins over the defaults. For any output, keep the same teaching content and all the rules above. For a presentation, put one idea on each slide, and end with a recap slide.
