# Briefing config

Settings for the daily-briefing skill. The skill copies this file into the working
folder on the first run. Edit the copy in the working folder, not this one.

Starter version: 2026-12-16

## Publishing

- **Vercel project:** daily-briefing
- **Live URL:** https://daily-briefing-puce.vercel.app
- **Publish to Vercel:** yes

These are the author's values. On your own account, set your own project name and
leave the live URL blank (the skill then uses the URL the deploy prints), or set
"Publish to Vercel" to no.

## Google News is a topic signal, not a story source

The Google News feed (`web-proxy-smoky.vercel.app/google/...`) gives only headlines and
locked redirect links, so its items rarely have enough content to summarize.

- Use its headlines to see which topics are big today, and rank matching stories higher.
- Pick a story only when a direct feed (or the publisher's own page) gives enough text.
- Don't decode Google News redirect links.
- Search a Google News headline only when the topic is big and no direct feed covers it.
  Keep it to about 5 searches per run.

## Feeds that give only links or short blurbs

- `news.ycombinator.com/rss` (Hacker News's own feed) lists links to other sites. Open the
  linked article for content. It shows the current top 30, so some entries are days old: keep
  only those in the 24-hour window. Its `robots.txt` asks for 30 seconds between requests.
  It replaced `hnrss.org/frontpage` on 2026-12-14, because that copy often failed.
- `feed.infoq.com` gives only short blurbs. Open the linked article for content.
- `ai-muninn.com/zh-TW/feed.xml` gives only short blurbs. Its article pages load with plain
  `curl` and carry the full text. The feed is large (about 200 KB, every post ever), and
  each `pubDate` is the date only, at 00:00 UTC. Compare by date, so a post from yesterday
  is not dropped from the 24-hour window.

Skip items whose page can't be read.

## 36Kr: read article pages with playwright-cli

The 36Kr feed (`rsshub-sand-nine.vercel.app/36kr/...`) often gives only headlines. Its
article pages show a security check (火山引擎 正在进行安全检测) to `curl`, but load
normally in a real browser. Tested 2026-12-14: 18 of 18 articles read in full.

- Open one named session, read every 36Kr item in the window with it, then close it:

  ```bash
  playwright-cli -s=kr open about:blank
  playwright-cli -s=kr --raw run-code "async page => {
    await page.goto('<article URL>', { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.articleDetailContent', { timeout: 20000 });
    return await page.locator('.articleDetailContent').first().innerText();
  }"
  playwright-cli -s=kr close
  ```

- Run it from a temporary folder, because it writes a `.playwright-cli/` folder where it runs.
- Read one page at a time, with about 3 seconds between pages.
- If the check stays up, or a CAPTCHA or login appears, stop and use the 36Kr headlines as a
  topic signal only. Don't try to get around it. Report it in the log.
- If `playwright-cli` is missing, open no 36Kr pages, with any other tool. Use the feed text
  when an item has some; otherwise use its headline as a topic signal only.
- Articles are in Simplified Chinese. Write the summary in Traditional Chinese (Taiwan).

## The Register: use the tollbit address as claude-code

The Register's `robots.txt` blocks every robot it doesn't name. `claude-code` is allowed, and
the site sends it to `tollbit.theregister.com`, its address for AI tools. Tested 2026-12-14.

- Fetch the feed and any article with `curl -sL -A "claude-code"`. Don't use a browser
  User-Agent for this site.
- The feed `https://tollbit.theregister.com/headlines.atom` carries the full text in
  `content:encoded`, so an article page is rarely needed.
- To open one article, change `www` to `tollbit` in its link. That copy can be slightly older
  than the feed, so prefer the feed text when both exist.
- On the briefing page, link to the normal `www.theregister.com` address. The feed's own
  links already use it.
- If the site refuses `claude-code`, report it in the log. Don't switch to another name.

## Ars Technica: use the feed text only

The `robots.txt` on `arstechnica.com` refuses Claude by name, so its article pages are off
limits. The feed address, `feeds.arstechnica.com`, has no such block. Checked 2026-12-14.

- Fetch the feed with `curl -sL -A "claude-code"`. Don't use a browser User-Agent for this site.
- Never open an `arstechnica.com` article page, even when another feed (such as Hacker News)
  links to it.
- The feed gives only the start of each story (about 700 to 2,000 characters). Write a shorter
  summary from it, and say in the item's `note` that it is based on the feed text only.
- If that is too thin to summarize, use another outlet's story on the same topic, or skip it.
- On the briefing page, still link readers to the normal article address.

## The Verge: never open its pages

The `robots.txt` on `www.theverge.com` refuses Claude by name, and the site refuses Claude's
requests for both its feed and its articles. Its feed was removed from `news-sources.lst` on
2026-12-14.

- Never open a `theverge.com` page, even when another feed (such as Hacker News) links to it.
- Use another outlet's story on the same topic, or skip it.

## Logs

Write feed status, failures, and length-check results to `briefing-YYYY-MM-DD.log`
in the working folder. Don't put a 來源說明 section in the HTML page.

## Dropped feeds

Feeds that were removed from the starter `news-sources.lst`. If a working copy still lists
one, skip it.

- `https://www.theverge.com/rss/index.xml`: the site refuses Claude (removed 2026-12-14).
- `https://www.theregister.com/headlines.atom`: refuses unnamed robots; replaced by
  `https://tollbit.theregister.com/headlines.atom` (2026-12-14).
- `https://hnrss.org/frontpage`: often failed; replaced by `https://news.ycombinator.com/rss`
  (2026-12-14).
