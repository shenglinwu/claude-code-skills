---
name: "daily-briefing"
description: "Generate a daily tech news briefing: read RSS feeds, curate 40 de-duplicated items from the past 24 hours, summarize and translate them, and output an HTML page with source links."
model: sonnet
---

# Daily Briefing

Build a daily news briefing for engineers from a list of RSS feeds. Read the feeds, keep what was posted in the past 24 hours, pick the 40 items the audience will care about most, summarize each one, translate the summaries, and publish everything as a single self-contained HTML page with the original links.

## Settings

Use these defaults unless the user says otherwise in their request or in the `briefing-config.md` file in the working folder:

- **Working folder:** the folder that holds `news-sources.lst`. If the user names none, use the current folder when it holds `news-sources.lst`; otherwise ask once, and suggest `~/daily-briefing`. Create the folder if it is missing. See "Starter files" below for the first run.
- **Audience:** engineers interested in breaking news, technology trends, new releases, hands-on guides, and popular tools.
- **Item count:** 40.
- **Window:** the 24 hours before the run starts, in the user's local time zone.
- **Output language:** Traditional Chinese (Taiwan), in natural Taiwanese phrasing (軟體, 程式, 資料, 影片, 伺服器, 網路, 記憶體, 晶片, 使用者, 預設, 支援, 資安, 開源, 輝達 for NVIDIA). Users can set another language.
- **Summary length:** 200–300 English words, which is about 450–700 characters in Chinese.
- **Suggestions:** after each summary, add about 100 English words (roughly 150–250 Chinese characters) under the heading 「建議」, covering the likely impact on the reader and concrete actions they could take. Users can turn this off.
- **Page title:** 科技新聞精選 followed by the date. Leave the audience out of the title.
- **Output files:** `briefing-YYYY-MM-DD.html` in the working folder, where the date is today's date in the user's time zone, worked out at run time (never a date from an earlier run, an old file name, or this skill's text). Every run also overwrites `briefing-today.html` in the same folder with an exact copy of the file it just made, so the user can reload one fixed file to see the latest briefing. See step 7.
- **Keep:** the dated briefings from the last 7 days, today included. After today's files are saved and checked, delete older `briefing-YYYY-MM-DD.html` and `briefing-YYYY-MM-DD.log` files from the working folder. See step 7.
- **Vercel publishing:** after `briefing-today.html` passes the step 7 check, redeploy it to production on the Vercel project named under "Publishing" in `briefing-config.md`, so the live URL always shows the latest briefing. See step 8. If that section is missing or says "Publish to Vercel: no", skip step 8.

## Starter files

This skill folder holds two starter files next to this `SKILL.md`:

- `news-sources.lst`: the feed list, one URL per line. Lines that are blank or start with `#` are not feeds.
- `briefing-config.md`: publishing settings and per-feed notes.

On every run, before step 1, check the working folder. If it has no `news-sources.lst` or no `briefing-config.md`, copy the missing file from this skill folder, and tell the user you did. Never overwrite a copy that is already there, because the user may have edited it. After that, read both files from the working folder only, except as described in "Old copies of the starter files" below.

About the starter feed list:

- The Google News entry gives only headlines and redirect links, so it serves as a topic signal (see step 2). The direct feeds after Simon Willison's give real article links, and most carry the full text.
- The two `web-proxy-smoky.vercel.app` entries go through a personal Vercel proxy run by the author of this skill, and it may not stay available. Tell users who share this skill that they can deploy their own proxy (see "Setting up your own proxy" at the end) and swap the URLs.
- The `rsshub-sand-nine.vercel.app` entries use a public RSSHub mirror. If it stops working, swap in another RSSHub mirror with the same path.

### Old copies of the starter files

Each starter file has a version line near the top: `# starter-version: YYYY-MM-DD` in `news-sources.lst`, and `Starter version: YYYY-MM-DD` in `briefing-config.md`. The skill raises it each time the starter's feeds or site rules change.

On every run, compare the version line in each working-folder copy with the one in this skill folder. If the working copy has no version line, or an older date:

1. Don't overwrite it, and don't stop the run.
2. Find the differences:
   - feed URLs that are in the starter's `news-sources.lst` but not in the working copy
   - feed URLs in the working copy that the starter's `briefing-config.md` lists under "Dropped feeds"
   - `## ` section headings in the starter's `briefing-config.md` that the working copy lacks
3. If there are no differences other than the version line, just say so in the report, and tell the user they can copy the new version line in.
4. Otherwise, for this run, use the starter's site rules together with the working copy's:
   - The starter's limits always win, even over an older rule for the same site in the working copy: "never open", a required User-Agent, "feed text only", and "Dropped feeds". So skip every dropped feed, for example The Verge.
   - The starter's other rules (how to read a site) apply only where the working copy has no rule for that site.
   - Every later step means these combined rules when it says "`briefing-config.md`".
5. Put the warning on the first line of the report, and in the log. List the differences, and tell the user to merge them into the working copy, keeping their own Publishing section (the starter holds the author's Vercel values), and then copy in the new version line.

This matters most where the working folder was set up by an older version of the skill, for example in a cloud agent, because there the copy is never refreshed.

## How to run it

### 0. Check the tools

Before step 1, find out what this environment can do, and write the result to the log. The rest of the run uses these answers.

| Check | How | If it fails |
|---|---|---|
| Shell | Run any command | Use the fetch tool for every feed. Sites whose rules need `curl` are marked failed, not opened another way. |
| `curl` reach | For each feed whose rule names a User-Agent (now `tollbit.theregister.com` and `feeds.arstechnica.com`), run `curl -s -o /dev/null -m 15 -A "<that User-Agent>" -w '%{http_code}' <feed URL>` | An HTTP status from the site (200, 403, 404 and so on) means the host is reachable. A connection failure (status `000`) or a deny page from the environment's own proxy means the host is not on the network access list. Note each such host. |
| Web-reading tool | Fetch one feed you will read anyway | If neither the tool nor `curl` works, stop and tell the user. |
| `playwright-cli` | `command -v playwright-cli` | Open no 36Kr pages. See the 36Kr section of `briefing-config.md`. |
| `vercel` | `command -v vercel`, else `command -v npx` | See step 8. |

When a site refuses you during this run (the fetch tool refuses it, or its `robots.txt` disallows it), don't reroute it through a proxy, mirror or relay. That refusal is final for this run. The proxy and RSSHub feeds already listed in `news-sources.lst` are not affected by this rule.

In the report and the log, list each missing tool and each host that `curl` could not reach, and tell the user what fixes it: install the tool, or add the host to the environment's network access list. Name the exact host.

### 1. Read the feeds

Read every feed in `news-sources.lst`. Use whatever fetch tool the environment has. If the shell has network access, `curl` with a browser User-Agent works too, except for sites where `briefing-config.md` names another User-Agent or says not to open the pages. Those per-site rules come first, in every step.

- When a site's rule says to read it with `curl` and step 0 found that `curl` can't reach that host, mark the feed failed with the reason "host not on the network access list", and name the host in the report. Don't fall back to the fetch tool for it: these sites allow only the named User-Agent, which the fetch tool can't send.
- When the fetch tool refuses a site (for example, it says the site is blocked or its `robots.txt` disallows it), mark it failed right away. Don't retry it, and don't open other pages from that site for the rest of the run.
- Long feeds come back cut off. Keep reading at later offsets until you reach items older than the window, or the end of the feed.
- If a feed fails, try it twice more before giving up. A refusal (above) is not retried.
- RSSHub mirrors (any feed whose host name contains `rsshub`, such as `rsshub-sand-nine.vercel.app`) often fail to respond for a while and then recover. Try each one once in the first pass. If it fails, move on without the immediate retries, and come back after every other feed has been read. Then retry it up to 3 more times, with a short pause between tries and a fresh-copy parameter each time (`?v=2`, `?v=3`, `?v=4`, or `&v=N` when the URL already has a query string). Give up only after all 3 retries fail, and report how many attempts were made.
- Some fetch tools cache results for several minutes. If a feed failed and you are retrying, add a dummy query parameter (such as `?v=2`, or `&v=2` when the URL already has a query string) so you get a fresh copy.
- If a feed returns a Cloudflare check page (HTTP 403 with the title "Just a moment..."), it needs a real browser. Don't try other tools, mirrors, or relay services to get around it. Mark it failed, and in the report suggest replacing it with a similar feed that loads.
- Record which feeds worked, which failed and why, and which had no items in the window.

Keep items whose publish date falls in the window. Convert every date to UTC before comparing, because feeds use different time zones.

### 2. Skim every story, then pick

Pick from what each story says, not from its headline alone, because a strong story can have a dull headline.

1. **Skim every item in the window.** For each one, read the opening of its text (about the first 150 words) and write a one-line gist: what happened, and why an engineer might care.
   - When the feed carries real text (`content:encoded`, `content`, or a long `description` or `summary`), skim that. Don't open the page.
   - When the feed gives only a headline or a blurb under about 50 words (for example Hacker News, The Hacker News, InfoQ, TechCrunch), open the article and skim its first few paragraphs. If the page can't be read, use the blurb and mark the gist "blurb only". Site rules in `briefing-config.md` come first: for example, open 36Kr pages only with `playwright-cli`, and never open Ars Technica or The Verge pages.
   - Google News items stay headline-only, because their redirect links can't be opened. They serve as the topic signal (see below), not as skimmed stories.
   - Opening many pages is slow. When more than about 30 pages need opening, split them across parallel helpers (subagents) if the environment has them, and have each return only its gists.
2. **Keep the gist list.** Save it to a temporary file, one line per item: number, source, headline, gist. Choose from this list, not from the raw headlines.
3. **Pick with the rules below.**

- **Merge duplicates.** When several sources cover the same event, make it a single item and list every source link. Never list the same URL twice.
- **Rank for the audience.** Put hands-on guides, new tools and releases, security incidents, and major industry news first. Drop event listings, job posts, and stories that matter only to consumers.
- **Use Google News as a topic signal.** Its headlines show which topics are big today, so rank matching stories from other feeds higher. Pick a Google News story itself only when a direct feed or the publisher's own page gives enough text. Don't try to decode its redirect links.
- **Fill 40 slots.** If the window has fewer than 40 distinct items, use what exists and don't pad with older news.
- **Don't pick items you can't summarize.** If neither the feed nor the article has enough real content to write the summary, skip the item and choose another.

### 3. Get enough content to summarize

Many feed descriptions are too short for a 200–300 word summary.

- Reuse what you read while skimming in step 2. Open the article when the feed text is still thin.
- When the article page blocks you, check whether the feed itself carries the full text in `content:encoded`. MarkTechPost, Juejin, and CyberQ do, so read the feed rather than the article page for those. 36Kr's feed often gives only headlines; `briefing-config.md` says how to read its pages. That needs `playwright-cli`; when step 0 found none, follow the 36Kr rule for that case, and don't try to read its pages another way. Simon Willison's Atom feed carries the full post in its `summary` element.
- Simon Willison's feed mixes long posts with short link posts, quotes, and release notes. Merge the short ones into related stories or skip them, rather than giving each its own item.
- Google News feed links are redirect addresses (`news.google.com/rss/articles/...`) that fetch tools usually can't follow. First look for the same story in the direct feeds. Search for the headline only when the topic is big and no direct feed covers it, and keep it to about 5 searches per run. If you only find coverage from other outlets, use that, and list it as an extra link.
- The Hacker News front page feed (`news.ycombinator.com/rss`) lists links to other sites. Open the linked article for content, and skip items whose page can't be read.
- If you can't get enough content, write a shorter summary and say inside the item what it was based on (for example, "based only on the RSS description").

### 4. Write each item

For each item:

- **Title:** a translated headline in the output language.
- **Original title:** the headline as the source published it.
- **Source and time:** the outlet name and the publish time in the user's time zone.
- **Summary:** what happened, with the key numbers, names, dates, and versions. Base it only on what the sources say. Mark vendor-reported benchmarks or claims as self-reported, and note any limitations the source mentions.
- **Suggestions (建議):** likely impact on an engineer and concrete next steps, such as what to check, try, patch, or watch. Keep it practical and tied to this story. This is the one place for your own judgment; mark it as advice, not fact.
- **Links:** every source link for the item. For Google News redirect links, label them as redirects (for example "Ars Technica（Google News 轉址）").
- **Punctuation:** in Chinese text, use full-width marks: ，：；（）？！ and 「」 for quotes, never `,` `:` `;` `(` `)` `?` `!`. Keep ASCII only where it is part of the thing itself: numbers and times (1,000, 08:58), URLs, code and commands (`lead()`, `REPACK (CONCURRENTLY)`), and names such as re:Invent. The original title stays exactly as the source published it.
- **Technical numbers:** keep the English number form for model parameters, token counts (context length, output limits, tokens used), network speed, performance throughput, storage and data size, and similar technical quantities. Don't turn them into Chinese number words such as 萬, 億, 兆 or 千兆. Write 總參數 1.1T, not 總參數 1.1 兆; 55B 參數, not 550 億參數; 1M token, not 100 萬 token; Gigabit 網卡, not 千兆網卡. Money and counts of things stay in Chinese number words: 600 億美元, 19.5 萬筆報告.

### 5. Build the page

Build the page with `render_briefing.py`, which sits next to this `SKILL.md`. It holds the page design, so every briefing looks the same. Don't write the HTML or CSS by hand, and don't change the design during a run.

1. Write the items to a JSON file in a temporary folder, in the format shown at the top of `render_briefing.py`: `lang`, `title`, `window`, `count`, and `categories`, each with its `items` (`source`, `time`, `title`, `original_title`, `summary` paragraphs, optional `note`, `advice` paragraphs, and `links` with `label` and `url`). All strings are plain text; the script escapes them.
2. In the working folder, run `python3 <this skill folder>/render_briefing.py <items.json> briefing-YYYY-MM-DD.html`.

What the script makes: one HTML file (inline CSS, no scripts; fonts from Google Fonts: Iansui 芫荽 for Chinese, Hanken Grotesk for Latin, with system fonts as the offline fallback) with a sticky row of category links and counts, a masthead with the title, the covered window and the item count, a numbered contents list of every headline, then one ruled section per category. Each item shows its number, source, time, title, original title, summary, note, 建議 box and links. It follows the reader's light or dark setting through `prefers-color-scheme` and works on phone and desktop.

- **Categories:** suggested 焦點新聞, 資安, AI 模型與研究, 開發者工具與實務, 基礎設施與能源, 產業與市場. The script drops empty ones.
- **Language:** set `lang` to `zh-Hant-TW` for Traditional Chinese.
- **Thin items:** put what the summary was based on in `note`.

Don't put a source-status section (來源說明) on the page. Readers don't need it. Write it to `briefing-YYYY-MM-DD.log` in the working folder instead: which feeds were read, which failed and why, which had nothing in the window, how many items were skimmed (from feed text, from opened pages, blurb only, and headline-only), the item count, thin or merged items, and the step 6 check results.

### 6. Check it and report

Before delivering, run checks in code:

- The page parses, and the number of `<article>` elements matches the number of items.
- No URL appears twice.
- Summary and suggestion lengths fall in range. List any that don't.
- For Chinese output, search for common Simplified characters (such as 数据, 软件, 视频, 信息, 网络). Only original headlines quoted as-is may contain them.
- For Chinese output, `render_briefing.py` turns ASCII punctuation into full-width where it touches Chinese text, and prints a `check punctuation:` line for each ASCII mark it was not sure about. Read each line: fix the real ones in the JSON (for example `MoE,AA` becomes `MoE，AA`) and render again; leave code, numbers and names as they are.
- For Chinese output, search the title, summary and advice text for 萬, 億, 兆 and 千兆 next to parameters, token counts, speeds, throughput or sizes, and rewrite them in the English number form (step 4, technical numbers).

### 7. Save both files, confirm the copy, and delete old briefings

This step is required on every run. The run isn't finished until `briefing-today.html` holds today's briefing.

1. Write today's dated file, `briefing-YYYY-MM-DD.html`, to the working folder.
2. Overwrite `briefing-today.html` in the same folder with the same bytes, and copy from the file you just wrote, never from an older dated file. Use whatever reaches the working folder:
   - **Local shell:** `cp briefing-YYYY-MM-DD.html briefing-today.html`, or on Windows PowerShell `Copy-Item briefing-YYYY-MM-DD.html briefing-today.html -Force`.
   - **Remote folder through a file bridge** (for example, a cloud session writing to the user's computer with a commit or upload tool): send the same generated file twice, once to each path, in the same call or right after. Overwrite the existing `briefing-today.html` even though it is older; don't skip it because it already exists, and don't keep an old version on the grounds that the file changed since it was last read.
   - **No access to the user's folder:** send both files to the user and say that they need to replace `briefing-today.html` themselves.
3. Check the result by listing or reading back the folder. `briefing-today.html` must have the same size as today's dated file (or the same hash, where you can compute one), and its `<title>` must contain today's date. If either check fails, copy again once, check again, and if it still fails, tell the user plainly that `briefing-today.html` was not updated.
4. If the dated file couldn't be written, leave `briefing-today.html` as it was, so it never points at a half-written briefing.
5. Delete old briefings, but only after item 3 passed. If any check above failed, delete nothing, so the user never loses an older briefing on a bad run. Keep every dated file from the last 7 days, which is today and the 6 days before it in the user's time zone, and delete each `briefing-YYYY-MM-DD.html` and `briefing-YYYY-MM-DD.log` with an older date. Read the date from the file name, not from the file's modified time. Touch only files whose whole name matches one of those two patterns: never delete `briefing-today.html`, `news-sources.lst`, `briefing-config.md`, `vercel-site/`, or anything else. In a bash or zsh shell, run this from the working folder; it prints each file it deletes:
   ```
   python3 - <<'PY'
   import datetime, pathlib, re
   cutoff = (datetime.date.today() - datetime.timedelta(days=6)).isoformat()
   for p in sorted(pathlib.Path(".").iterdir()):
       m = re.fullmatch(r"briefing-(\d{4}-\d{2}-\d{2})\.(html|log)", p.name)
       if m and p.is_file() and m.group(1) < cutoff:
           p.unlink()
           print("deleted", p.name)
   PY
   ```
   On Windows PowerShell, which has no `<<` here-documents, save the same Python lines to a file in a temporary folder and run `python <that file>` from the working folder. Through a file bridge, list the folder and delete the same files one by one. With no access to the user's folder, tell the user which old files they can delete. Then list the folder again and confirm that no dated briefing or log older than the cutoff is left and that today's dated file and `briefing-today.html` are still there.

### 8. Redeploy to Vercel

Run this step only when `briefing-config.md` says "Publish to Vercel: yes", and only after step 7 confirmed that `briefing-today.html` holds today's briefing. If step 7 failed, skip it, so the live site never shows a broken or old briefing, and say so in the report.

1. **Copy.** Copy `briefing-today.html` to `vercel-site/index.html` inside the working folder (create `vercel-site/` if it is missing). Only that one file goes in `vercel-site/`, so nothing else from the working folder is uploaded.
2. **Find the CLI.** Use `vercel` when step 0 found it. If it is missing but `npx` works, use `npx --yes vercel` in its place for every `vercel` command below. That downloads the CLI, so `registry.npmjs.org` must be reachable; if the download fails, treat the CLI as missing and name that host in the report. If neither works, don't deploy: tell the user to install the CLI with `npm i -g vercel`, and report that the site was not updated.
3. **Check login.** There are two ways to log in:
   - **Token** (for cloud agents and other sessions where no one can type a login): when the `VERCEL_TOKEN` environment variable is set, add `--token "$VERCEL_TOKEN"` to every `vercel` command. Never print the token or write it to a file or the log. If `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` are also set, the CLI deploys to that project without a linked folder.
   - **Saved login:** otherwise, use the login saved on this computer.

   Run `vercel whoami` (with the token, when there is one). If it fails, don't deploy. Tell the user to run `! vercel login` on a computer where they can type, or, in a cloud agent, to set `VERCEL_TOKEN` (made under Account Settings, Tokens on vercel.com), `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` (both in `.vercel/project.json` of a folder linked to the project). Report that the site was not updated. If it fails with a network error, say that `api.vercel.com` and `vercel.com` must be on the network access list.
4. **Deploy.** From `vercel-site/`, run:
   ```
   vercel deploy --prod --yes --project <Vercel project>
   ```
   where `<Vercel project>` is the name from `briefing-config.md`. When `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` are set, leave out `--project`, because the IDs already choose the project; check after the deploy that the printed project name matches `briefing-config.md`, and report it if it doesn't. This updates the existing production site. The user approved production deploys of that project for this skill. If the project is missing (for example, a new account), add `--create-if-missing`.
5. **Verify.** Fetch the live URL from `briefing-config.md` with `curl` (if it is blank, use the production URL the deploy command printed). It must return HTTP 200, the same byte size as `briefing-today.html`, and a `<title>` with today's date. If `curl` can't reach the site, use the fetch tool with a fresh-copy parameter (`?v=` and the time) instead. That tool may not show the status or the exact bytes, so accept the page when its title has today's date, and report that the status and size were not checked. A CDN cache can serve the old page for a short time: if the check fails, wait about 10 seconds and fetch again, up to 3 times.
6. **On failure.** If the deploy command fails or the check still fails, run `vercel inspect <deployment-url>` and `vercel logs <deployment-url>`, show the error lines, and tell the user plainly that the live site still shows the older briefing. Don't retry the deploy more than once.

The local files from step 7 are the main output. A failed deploy never undoes them.

Then tell the user:

- first, the warning about any old starter-file copy (see "Old copies of the starter files")
- the output paths (the dated file and `briefing-today.html`), and that the copy was checked
- which old dated briefings and logs were deleted (or that none were older than 7 days, or why the cleanup was skipped)
- the Vercel result: the live URL, and that it was checked (or why the deploy was skipped or failed)
- the environment: any missing tool and any host `curl` could not reach, each with its fix (from step 0)
- how many feeds were read, which failed (and the error), and which had no items in the window
- how many stories were skimmed, and the item count
- any summaries based on thin content, and any merged stories

## Setting up your own proxy

Google News blocks automated readers, and MarkTechPost's firewall blocks requests for its feed that don't look like a browser. A small Vercel project gets around both.

`vercel.json`:

```json
{
  "rewrites": [
    { "source": "/google/:path*", "destination": "https://news.google.com/:path*" },
    { "source": "/marktechpost/feed", "destination": "/api/marktechpost-feed" },
    { "source": "/marktechpost/:path*", "destination": "https://www.marktechpost.com/:path*" }
  ]
}
```

`api/marktechpost-feed.js`:

```js
export default async function handler(req, res) {
  const upstream = await fetch("https://www.marktechpost.com/feed/", {
    headers: {
      "User-Agent":
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 " +
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
      "Accept": "application/rss+xml,application/xml;q=0.9,text/html;q=0.8,*/*;q=0.7",
      "Accept-Language": "en-US,en;q=0.9",
      "Referer": "https://www.marktechpost.com/",
    },
  });
  const body = await upstream.text();
  res.setHeader("Content-Type", "application/rss+xml; charset=utf-8");
  res.setHeader("Cache-Control", "s-maxage=1800, stale-while-revalidate=3600");
  res.status(upstream.status).send(body);
}
```

The feed rule has to come before the catch-all `/marktechpost/:path*` rule, because Vercel uses the first match. Plain rewrites can't change request headers, which is why the feed needs a function. After deploying, replace `web-proxy-smoky.vercel.app` in `news-sources.lst` with your own domain.

Other Google News topics or searches work through the same `/google/` route, for example `/google/rss/search?q=site:example.com&hl=en-US&gl=US&ceid=US:en`. Keep proxy URLs short, because some fetch tools reject very long URLs.

If a site blocks you, check that working around the block fits its terms. Caching responses, as the function above does, keeps the load on the site small.