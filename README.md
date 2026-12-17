# B2B GEO Audit Kit

> **B2B Campaign Toolkit**, step 4 of 10
>
> [1. Position](https://github.com/rachelhong-marketing/b2b-product-marketing-agent) → [2. Plan](https://github.com/rachelhong-marketing/b2b-campaign-assistant) → [3. Content](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) → **4. Audit** → [5. Set up](https://github.com/rachelhong-marketing/b2b-paid-media-planner) → [6. Test](https://github.com/rachelhong-marketing/b2b-campaign-test-planner) → [7. Reach](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent) → [8. Report](https://github.com/rachelhong-marketing/b2b-campaign-reporting-agent) → [9. Prove](https://github.com/rachelhong-marketing/b2b-pipeline-attribution-tool) → [10. Optimize](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer)

A readiness audit, at two levels, for SEO (search engine optimization), AEO (answer engine optimization) and GEO (generative engine optimization). It checks whether search engines and AI tools can reach a B2B web page, find a direct answer on it, read its markup and trust it. The **page audit** checks single pages and site access. The **strategy audit** looks at the whole content plan: which buyer questions have a page, which pages compete, which are stale or unlinked, and whether the funnel is balanced. A Claude skill explains the results and rewrites the weak sections.

All data here is made up. Fernhill Software is a fictional company that sells a data quality platform. The sample site in `sample-site/` has one well-built page and one weak page, so you can see both results.

Python 3 only, no packages to install.

## Try it

```
python3 -m geoaudit audit sample-site
python3 -m geoaudit audit sample-site --out output/audit.md
python3 -m geoaudit strategy sample-site --questions sample-data/questions.csv --inventory sample-data/inventory.csv --out output/strategy.md
python3 -m unittest discover -s tests
```

The first command prints the page audit. Examples: [page audit](docs/example-report.md) and [strategy audit](docs/example-strategy-report.md).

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

## The strategy audit

It reads three things: your pages, a list of the buyer questions you want to be found for (`question, stage, priority`), and optionally your content inventory (`url, title, stage, publish_date, visits, conversions, promotion_spend, channel`, the same file the Content Strategy Assistant uses).

| It reports | How |
|---|---|
| Question coverage | Each buyer question is marked covered, partly covered or no page, by matching its words against each page's title and headings |
| Competing pages | Two or more pages that both answer the same question, so AI tools and search engines have to pick one |
| Pages not ready to quote | A page that answers a target question but scores low on the page audit |
| Stale pages | Not updated in over a year (the date comes from the page's markup, then the inventory) |
| Unlinked pages | Pages with no internal link pointing at them |
| Funnel balance | Pages, questions and covered questions at the top, middle and bottom of the funnel |
| Do next | A ranked list: write, add a section, merge, fix, refresh, link |

Matching is a word-overlap heuristic, so it will sometimes miss a page that answers a question in different words, or match one loosely. Read the matches before acting on them.

## What this does not promise

No search engine or AI tool publishes its ranking or citation rules. These checks follow common recommendations and make a page easier to find and quote. A high score does not guarantee a ranking or a citation. To measure results, test the same buyer questions each month in ChatGPT, Perplexity, Google AI Overviews, Claude and Microsoft Copilot, and log what happens. The [Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) in the same toolkit has a citation log and report for that.

## The Claude skill

`.claude/skills/geo-audit/SKILL.md` tells Claude how to run the checker, explain the findings in plain language, separate blockers from polish, rewrite the weakest page in answer-first form without inventing facts, and rank the fixes by who does them and how much effort they take.

## How it relates to the rest of the toolkit

The [Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) finds topics and checks a **draft** before you publish. This kit audits what is **published** and how the whole plan holds together. They share one file format on purpose: the same content inventory CSV goes into both, and the buyer questions can come from the assistant's audience research. Keep them as two tools, because one works before you publish and the other after.

## Files

```
geoaudit/                 the checker (parse, checks, robots, fetch, report, strategy, cli)
sample-site/              a made-up Fernhill Software site: five pages of different quality, robots.txt, sitemap.xml
sample-data/              made-up buyer questions and content inventory for the strategy audit
tests/test_geoaudit.py    24 tests, including one that scans the repo for private names
.claude/skills/geo-audit/ the Claude skill
docs/example-report.md    the page audit for the sample site
docs/example-strategy-report.md  the strategy audit for the sample site
```

MIT license.

## The B2B Campaign Toolkit

Ten tools, one per step of a B2B campaign, from positioning to optimizing live spend. Each works on its own; together they cover the whole cycle. All sample data is made up.

| Step | Tool | What it does |
|---|---|---|
| 1. Position | [B2B Product Marketing Agent](https://github.com/rachelhong-marketing/b2b-product-marketing-agent) | Assist the product marketer: draft ideal customer profile hypotheses from deals, target accounts and sales notes, read competitors' public websites for competitive intelligence, and suggest positioning and messaging moves, plus persona guides, pitch deck outlines and messaging pillars backed by approved proof. The product marketer decides. |
| 2. Plan | [B2B Campaign Assistant](https://github.com/rachelhong-marketing/b2b-campaign-assistant) | Turn the positioning into a campaign angle, write the campaign plan and core brief, then draft execution briefs, keywords, landing page and ad copy, all checked before launch. |
| 3. Content | [B2B Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) | Pick content topics inside the campaign angle from audience questions, news, competitors and keyword data, outline and check each piece so search and AI answer tools can quote it, and log whether AI answers cite you. |
| 4. Audit | **B2B GEO Audit Kit** (this repo) | Check that your pages can be found and quoted by search and AI answer tools, and audit the content strategy for coverage gaps, stale and competing pages and funnel balance. |
| 5. Set up | [B2B Paid Media Planner](https://github.com/rachelhong-marketing/b2b-paid-media-planner) | Forecast budget by channel from past results, plan channels and retargeting, then build and check tracking links before launch. |
| 6. Test | [B2B Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner) | Plan tests in waves, let the ad platform call the winner, check MQLs, and size tests when volume is small. |
| 7. Reach | [B2B Account Outreach and Nurture Agent](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent) | After launch, route leads to nurture or the SDR, find the gaps in target-account contacts from ZoomInfo or Clay, match LinkedIn followers and post engagers to your target accounts, and draft sequences, nurture emails and soft first notes for a person to approve. |
| 8. Report | [B2B Campaign Reporting Agent](https://github.com/rachelhong-marketing/b2b-campaign-reporting-agent) | Consolidate ad platform and CRM data into one file, check every channel and funnel stage for gaps, and draft insights. |
| 9. Prove | [B2B Pipeline Attribution Tool](https://github.com/rachelhong-marketing/b2b-pipeline-attribution-tool) | Check the CRM data can be trusted, then show sourced and influenced pipeline. |
| 10. Optimize | [B2B Paid Media Optimizer](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer) | Read ad results, find waste, wearing-out creatives and awareness problems, and recommend a capped budget move and the next tests. |

### Which tool is for your role

Teams are organized by function, and the steps cut across them. Start here:

| If you are a... | Start with |
|---|---|
| Product marketer | [1. Product Marketing Agent](https://github.com/rachelhong-marketing/b2b-product-marketing-agent) |
| Demand gen or campaign manager | [2. Campaign Assistant](https://github.com/rachelhong-marketing/b2b-campaign-assistant), [5. Paid Media Planner](https://github.com/rachelhong-marketing/b2b-paid-media-planner), [6. Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner), [7. Account Outreach and Nurture Agent](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent), [10. Paid Media Optimizer](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer) |
| Content marketer or SEO owner | [3. Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant), [4. GEO Audit Kit](https://github.com/rachelhong-marketing/b2b-geo-audit-kit) |
| Paid media manager | [5. Paid Media Planner](https://github.com/rachelhong-marketing/b2b-paid-media-planner), [6. Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner), [10. Paid Media Optimizer](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer) |
| SDR or ABM team | [7. Account Outreach and Nurture Agent](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent) |
| Marketing operations or analytics | [6. Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner), [8. Campaign Reporting Agent](https://github.com/rachelhong-marketing/b2b-campaign-reporting-agent), [9. Pipeline Attribution Tool](https://github.com/rachelhong-marketing/b2b-pipeline-attribution-tool) |

## About the author

**Rachel Hong** has worked in B2B demand generation and marketing analytics for more than ten years, at marketing and advertising technology companies. She builds campaigns, reporting and the AI workflows that help marketing teams plan and measure them.

[LinkedIn](https://www.linkedin.com/in/rachelhongatbaruch/)
