# B2B GEO Audit Kit

A readiness audit for SEO (search engine optimization), AEO (answer engine optimization) and GEO (generative engine optimization). It checks whether search engines and AI tools can reach a B2B web page, find a direct answer on it, read its markup and trust it. A Claude skill explains the results and rewrites the weak sections.

All data here is made up. Fernhill Software is a fictional company that sells a data quality platform. The sample site in `sample-site/` has one well-built page and one weak page, so you can see both results.

Python 3 only, no packages to install.

## Try it

```
python3 -m geoaudit audit sample-site
python3 -m geoaudit audit sample-site --out output/audit.md
python3 -m unittest discover -s tests
```

The first command prints a markdown report. [An example is in docs/example-report.md](docs/example-report.md).

To audit a live site you own or have permission to audit, give it one or more page URLs on the same site: `python3 -m geoaudit audit https://example.com/page-1 https://example.com/page-2`. It fetches slowly, reads robots.txt first and stops if the site disallows it.

## What it checks

| Area | What it looks at |
|---|---|
| Access | Does a noindex or nosnippet tag block the page? Is the main text in the HTML itself, not only in JavaScript? Does robots.txt block AI search and answer crawlers? Is there a sitemap and a canonical link? |
| Answers | Are subheadings written as buyer questions? Does each section open with a short, direct answer? Is there a list or table and specific numbers to quote? |
| Markup | Is there Article and FAQ structured data, and is it valid and complete? Are Open Graph tags set? |
| Trust | Is an author named, is there a date, and are outside sources linked? |
| Basics | Title and meta description length, one H1, heading order, image alt text. |

Blocking AI **training** crawlers (such as GPTBot) is shown as information, not a failure. It is a policy choice and does not by itself remove you from AI answers. `llms.txt` is also information only, because no major AI tool has confirmed it uses it.

## What this does not promise

No search engine or AI tool publishes its ranking or citation rules. These checks follow common recommendations and make a page easier to find and quote. A high score does not guarantee a ranking or a citation. To measure results, test the same buyer questions each month in ChatGPT, Perplexity, Google AI Overviews, Claude and Microsoft Copilot, and log what happens. The [Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) in the same toolkit has a citation log and report for that.

## The Claude skill

`.claude/skills/geo-audit/SKILL.md` tells Claude how to run the checker, explain the findings in plain language, separate blockers from polish, rewrite the weakest page in answer-first form without inventing facts, and rank the fixes by who does them and how much effort they take.

## How it relates to the rest of the toolkit

The [Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) checks a **draft** before you publish. This kit audits **published pages and site access** after. Use the first to write well and this one to confirm the live page can be reached and read.

## Files

```
geoaudit/                 the checker (parse, checks, robots, fetch, report, cli)
sample-site/              a made-up Fernhill Software site: a strong page, a weak page, robots.txt, sitemap.xml
tests/test_geoaudit.py    17 tests, including one that scans the repo for private names
.claude/skills/geo-audit/ the Claude skill
docs/example-report.md    the report the tool produces for the sample site
```

MIT license.
